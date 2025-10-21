from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import json
import os
from pathlib import Path
import aiohttp

from app.database import get_db
from app.models import RasterUpload
from app.schemas import RasterMetadata
from app.security import get_current_user
from app.raster_processing import RasterProcessor, process_netcdf_file
from app.config import settings

router = APIRouter()

# Create uploads directory if it doesn't exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_raster(
    file_url: str = Query(..., description="URL to raster file (NetCDF or GeoTIFF)"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Download and process raster data from URL
    """
    
    try:
        # Validate URL
        if not file_url.startswith(('http://', 'https://')):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid URL"
            )
        
        # Create user directory
        user_dir = Path(settings.UPLOAD_DIR) / f"user_{current_user['user_id']}"
        user_dir.mkdir(parents=True, exist_ok=True)
        
        # Download file
        filename = file_url.split('/')[-1]
        file_path = user_dir / filename
        
        async with aiohttp.ClientSession() as session:
            async with session.get(file_url) as resp:
                if resp.status != 200:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Failed to download file: {resp.status}"
                    )
                
                content = await resp.read()
                file_size = len(content)
        
        # Check file size
        file_size_mb = file_size / (1024 * 1024)
        if file_size_mb > settings.MAX_FILE_SIZE_MB:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size exceeds {settings.MAX_FILE_SIZE_MB}MB"
            )
        
        # Save file
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # Process raster
        metadata, layers = process_netcdf_file(str(file_path))
        
        # Create database record
        raster_upload = RasterUpload(
            user_id=current_user["user_id"],
            filename=filename,
            file_path=str(file_path),
            file_size=file_size,
            bounds=json.dumps(metadata.get("bounds", {})),
            layers=json.dumps(layers),
            metadata=json.dumps(metadata)
        )
        
        db.add(raster_upload)
        await db.commit()
        await db.refresh(raster_upload)
        
        return {
            "id": raster_upload.id,
            "filename": raster_upload.filename,
            "file_size": raster_upload.file_size,
            "bounds": json.loads(raster_upload.bounds),
            "layers": json.loads(raster_upload.layers),
            "uploaded_at": raster_upload.uploaded_at
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing raster: {str(e)}"
        )

@router.get("/uploads")
async def list_raster_uploads(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100)
):
    """List user's raster uploads"""
    
    stmt = (select(RasterUpload)
            .where(RasterUpload.user_id == current_user["user_id"])
            .offset(skip)
            .limit(limit))
    
    result = await db.execute(stmt)
    uploads = result.scalars().all()
    
    return [
        {
            "id": u.id,
            "filename": u.filename,
            "file_size": u.file_size,
            "bounds": json.loads(u.bounds),
            "layers": json.loads(u.layers),
            "uploaded_at": u.uploaded_at
        }
        for u in uploads
    ]

@router.get("/uploads/{upload_id}/metadata", response_model=dict)
async def get_raster_metadata(
    upload_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get metadata for raster upload"""
    
    # Verify user owns this upload
    stmt = select(RasterUpload).where(
        RasterUpload.id == upload_id,
        RasterUpload.user_id == current_user["user_id"]
    )
    result = await db.execute(stmt)
    upload = result.scalar_one_or_none()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Raster upload not found"
        )
    
    return {
        "id": upload.id,
        "filename": upload.filename,
        "bounds": json.loads(upload.bounds),
        "layers": json.loads(upload.layers),
        "metadata": json.loads(upload.metadata),
        "uploaded_at": upload.uploaded_at
    }

@router.get("/uploads/{upload_id}/layer/{layer_name}")
async def get_layer_data(
    upload_id: int,
    layer_name: str,
    time_index: int = Query(0, ge=0, description="Time index for temporal data"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get data from a specific raster layer"""
    
    # Verify user owns this upload
    stmt = select(RasterUpload).where(
        RasterUpload.id == upload_id,
        RasterUpload.user_id == current_user["user_id"]
    )
    result = await db.execute(stmt)
    upload = result.scalar_one_or_none()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Raster upload not found"
        )
    
    try:
        processor = RasterProcessor(upload.file_path)
        data = processor.get_layer_data(layer_name, time_index=time_index)
        processor.close()
        
        return data
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving layer data: {str(e)}"
        )

@router.get("/uploads/{upload_id}/compare")
async def compare_raster_layers(
    upload_id: int,
    layer1: str = Query(..., description="First layer name"),
    layer2: str = Query(..., description="Second layer name"),
    time_index1: int = Query(0, ge=0),
    time_index2: int = Query(1, ge=0),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Compare two raster layers or time steps"""
    
    # Verify user owns this upload
    stmt = select(RasterUpload).where(
        RasterUpload.id == upload_id,
        RasterUpload.user_id == current_user["user_id"]
    )
    result = await db.execute(stmt)
    upload = result.scalar_one_or_none()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Raster upload not found"
        )
    
    try:
        processor = RasterProcessor(upload.file_path)
        comparison = processor.compare_layers(
            layer1, layer2,
            time_index1=time_index1,
            time_index2=time_index2
        )
        processor.close()
        
        return comparison
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error comparing layers: {str(e)}"
        )

@router.get("/uploads/{upload_id}/timeseries")
async def get_timeseries(
    upload_id: int,
    layer: str = Query(..., description="Layer name"),
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Extract time series for a specific point"""
    
    # Verify user owns this upload
    stmt = select(RasterUpload).where(
        RasterUpload.id == upload_id,
        RasterUpload.user_id == current_user["user_id"]
    )
    result = await db.execute(stmt)
    upload = result.scalar_one_or_none()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Raster upload not found"
        )
    
    try:
        processor = RasterProcessor(upload.file_path)
        timeseries = processor.get_time_series(layer, lat, lon)
        processor.close()
        
        return timeseries
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error extracting time series: {str(e)}"
        )