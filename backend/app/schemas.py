from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List, Dict, Any

# ============ AUTH SCHEMAS ============
class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ============ DATA SCHEMAS ============
class DataUploadResponse(BaseModel):
    id: int
    filename: str
    file_size: int
    row_count: int
    columns: List[str]
    data_summary: Dict[str, Any]
    uploaded_at: datetime
    
    class Config:
        from_attributes = True

class DataRow(BaseModel):
    """A row from the uploaded dataset"""
    data: Dict[str, Any]
    
class DataQueryParams(BaseModel):
    skip: int = 0
    limit: int = 100
    filters: Optional[Dict[str, Any]] = None

class DataPreview(BaseModel):
    total_rows: int
    columns: List[str]
    data_types: Dict[str, str]
    rows: List[Dict[str, Any]]
    data_quality_report: Dict[str, Any]

# ============ RASTER SCHEMAS ============
class RasterBands(BaseModel):
    """Raster band information"""
    band_number: int
    name: str
    dtype: str
    min_value: float
    max_value: float
    mean_value: float
    nodata_value: Optional[float] = None

class RasterMetadata(BaseModel):
    """Raster file metadata"""
    filename: str
    crs: str
    bounds: Dict[str, float]  # minx, miny, maxx, maxy
    resolution: Dict[str, float]  # pixel size
    width: int
    height: int
    bands: List[RasterBands]
    
class RasterDataResponse(BaseModel):
    """Response containing raster data for visualization"""
    bounds: Dict[str, float]
    data: List[List[float]]  # 2D array of pixel values
    min_value: float
    max_value: float
    band_name: str
    
    class Config:
        arbitrary_types_allowed = True