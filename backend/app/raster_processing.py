"""
Raster data processing utilities
Handles NetCDF and GeoTIFF files
"""

import xarray as xr
import numpy as np
from typing import Dict, Any, List, Tuple, Optional
import json

class RasterProcessor:
    """
    Process and visualize raster (NetCDF/GeoTIFF) data
    """
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.ds = None
        self.metadata = None
        self._load_dataset()
    
    def _load_dataset(self):
        """Load raster dataset"""
        try:
            # Try to load as NetCDF
            self.ds = xr.open_dataset(self.file_path)
        except:
            try:
                # Try to load as rasterio (GeoTIFF)
                import rasterio
                import rioxarray
                self.ds = rioxarray.open_rasterio(self.file_path)
            except Exception as e:
                raise ValueError(f"Failed to load raster file: {str(e)}")
    
    def get_metadata(self) -> Dict[str, Any]:
        """Extract metadata from raster"""
        if self.ds is None:
            return {}
        
        metadata = {
            "dimensions": dict(self.ds.dims),
            "coordinates": list(self.ds.coords),
            "data_vars": list(self.ds.data_vars),
            "attributes": dict(self.ds.attrs)
        }
        
        # Get spatial info
        try:
            if 'lon' in self.ds.coords and 'lat' in self.ds.coords:
                metadata["bounds"] = {
                    "minx": float(self.ds.lon.min()),
                    "maxx": float(self.ds.lon.max()),
                    "miny": float(self.ds.lat.min()),
                    "maxy": float(self.ds.lat.max())
                }
        except:
            pass
        
        return metadata
    
    def get_available_layers(self) -> List[Dict[str, Any]]:
        """Get list of available data variables/layers"""
        if self.ds is None:
            return []
        
        layers = []
        for var_name in self.ds.data_vars:
            var = self.ds[var_name]
            layers.append({
                "name": var_name,
                "shape": list(var.shape),
                "dtype": str(var.dtype),
                "dimensions": list(var.dims),
                "min": float(np.nanmin(var.values)) if var.size > 0 else None,
                "max": float(np.nanmax(var.values)) if var.size > 0 else None,
                "units": var.attrs.get("units", "unknown")
            })
        
        return layers
    
    def get_layer_data(
        self, 
        layer_name: str, 
        time_index: Optional[int] = None,
        spatial_subset: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Extract data from a specific layer
        
        Args:
            layer_name: Name of the data variable
            time_index: Index of time dimension (if temporal data)
            spatial_subset: Dict with keys minx, maxx, miny, maxy for spatial subsetting
        
        Returns:
            Dict with data, bounds, and statistics
        """
        if self.ds is None or layer_name not in self.ds.data_vars:
            raise ValueError(f"Layer {layer_name} not found")
        
        var = self.ds[layer_name]
        
        # Select time index if available
        if time_index is not None and 'time' in var.dims:
            var = var.isel(time=time_index)
        
        # Apply spatial subsetting if provided
        if spatial_subset:
            try:
                var = var.sel(
                    lon=slice(spatial_subset['minx'], spatial_subset['maxx']),
                    lat=slice(spatial_subset['miny'], spatial_subset['maxy']),
                    method='nearest'
                )
            except:
                pass
        
        # Convert to numpy for JSON serialization
        data_array = var.values
        if data_array.ndim > 2:
            # If still multidimensional, take first slice
            data_array = data_array.flat[0] if isinstance(data_array.flat[0], np.ndarray) else data_array
        
        # Handle 2D data
        if data_array.ndim == 2:
            data_list = data_array.tolist()
        else:
            data_list = data_array.tolist()
        
        # Calculate bounds
        bounds = self._get_bounds()
        
        # Statistics
        valid_data = data_array[~np.isnan(data_array)]
        
        result = {
            "layer": layer_name,
            "bounds": bounds,
            "data": data_list,
            "shape": data_array.shape,
            "statistics": {
                "min": float(np.nanmin(data_array)) if valid_data.size > 0 else None,
                "max": float(np.nanmax(data_array)) if valid_data.size > 0 else None,
                "mean": float(np.nanmean(data_array)) if valid_data.size > 0 else None,
                "std": float(np.nanstd(data_array)) if valid_data.size > 0 else None,
                "count": int(valid_data.size)
            },
            "nodata_count": int(np.isnan(data_array).sum())
        }
        
        return result
    
    def compare_layers(
        self, 
        layer1: str, 
        layer2: str,
        time_index1: Optional[int] = None,
        time_index2: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Compare two layers (e.g., different time steps)
        
        Returns difference and relative change
        """
        data1 = self.get_layer_data(layer1, time_index1)
        data2 = self.get_layer_data(layer2, time_index2)
        
        arr1 = np.array(data1["data"])
        arr2 = np.array(data2["data"])
        
        if arr1.shape != arr2.shape:
            raise ValueError("Layers have different shapes")
        
        # Calculate differences
        difference = arr2 - arr1
        
        # Calculate relative change (avoid division by zero)
        with np.errstate(divide='ignore', invalid='ignore'):
            relative_change = np.where(arr1 != 0, (arr2 - arr1) / np.abs(arr1) * 100, 0)
            relative_change = np.nan_to_num(relative_change, nan=0, posinf=0, neginf=0)
        
        return {
            "layer1": layer1,
            "layer2": layer2,
            "difference": {
                "data": difference.tolist(),
                "min": float(np.nanmin(difference)),
                "max": float(np.nanmax(difference)),
                "mean": float(np.nanmean(difference))
            },
            "relative_change_percent": {
                "data": relative_change.tolist(),
                "min": float(np.nanmin(relative_change)),
                "max": float(np.nanmax(relative_change)),
                "mean": float(np.nanmean(relative_change))
            }
        }
    
    def get_time_series(
        self,
        layer_name: str,
        lat: float,
        lon: float
    ) -> Dict[str, Any]:
        """
        Extract time series for a specific point
        """
        if self.ds is None or layer_name not in self.ds.data_vars:
            raise ValueError(f"Layer {layer_name} not found")
        
        var = self.ds[layer_name]
        
        try:
            # Extract time series at point
            point_data = var.sel(lat=lat, lon=lon, method='nearest')
            
            times = None
            if 'time' in point_data.dims:
                times = point_data.time.values.tolist()
                values = point_data.values.tolist()
            else:
                values = [float(point_data.values)]
            
            return {
                "layer": layer_name,
                "location": {"lat": lat, "lon": lon},
                "times": times,
                "values": values
            }
        except Exception as e:
            raise ValueError(f"Failed to extract time series: {str(e)}")
    
    def _get_bounds(self) -> Dict[str, float]:
        """Get spatial bounds"""
        try:
            if 'lon' in self.ds.coords and 'lat' in self.ds.coords:
                return {
                    "minx": float(self.ds.lon.min()),
                    "maxx": float(self.ds.lon.max()),
                    "miny": float(self.ds.lat.min()),
                    "maxy": float(self.ds.lat.max())
                }
        except:
            pass
        return {"minx": 0, "maxx": 1, "miny": 0, "maxy": 1}
    
    def close(self):
        """Close dataset"""
        if self.ds:
            self.ds.close()


def process_netcdf_file(file_path: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Process NetCDF file and extract metadata and layers
    
    Returns:
        Tuple of (metadata, layers_list)
    """
    processor = RasterProcessor(file_path)
    
    metadata = processor.get_metadata()
    layers = processor.get_available_layers()
    
    processor.close()
    
    return metadata, layers