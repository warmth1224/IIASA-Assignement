from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import json
import os
import pandas as pd
from pathlib import Path

from app.database import get_db
from app.models import DataUpload, User
from app.schemas import DataUploadResponse, DataPreview
from app.security import get_current_user
from app.data_processing import clean_csv_data
from app.config import settings

router = APIRouter()

# Create uploads directory if it doesn't exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_data(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload and process CSV data
    
    - Handles missing headers
    - Cleans and standardizes data
    - Stores processed data and metadata
    """
    
    # Validate file
    if not file.filename.endswith(('.csv', '.txt')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only CSV and TXT files are supported"
        )
    
    try:
        # Save uploaded file
        user_dir = Path(settings.UPLOAD_DIR) / f"user_{current_user['user_id']}"
        user_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = user_dir / file.filename
        content = await file.read()
        
        # Check file size
        file_size_mb = len(content) / (1024 * 1024)
        if file_size_mb > settings.MAX_FILE_SIZE_MB:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size exceeds {settings.MAX_FILE_SIZE_MB}MB"
            )
        
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # Clean data
        cleaned_df, quality_report = clean_csv_data(str(file_path))
        
        # Save cleaned data
        cleaned_file_path = file_path.with_stem(file_path.stem + "_cleaned")
        cleaned_df.to_csv(cleaned_file_path, index=False)
        
        # Create database record
        data_upload = DataUpload(
            user_id=current_user["user_id"],
            filename=file.filename,
            file_path=str(file_path),
            file_size=len(content),
            row_count=len(cleaned_df),
            columns=json.dumps(cleaned_df.columns.tolist()),
            data_summary=json.dumps(quality_report)
        )
        
        db.add(data_upload)
        await db.commit()
        await db.refresh(data_upload)
        
        return {
            "id": data_upload.id,
            "filename": data_upload.filename,
            "file_size": data_upload.file_size,
            "row_count": data_upload.row_count,
            "columns": json.loads(data_upload.columns),
            "data_summary": json.loads(data_upload.data_summary),
            "uploaded_at": data_upload.uploaded_at
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing file: {str(e)}"
        )

@router.get("/uploads", response_model=list[DataUploadResponse])
async def list_uploads(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100)
):
    """List user's data uploads"""
    
    stmt = (select(DataUpload)
            .where(DataUpload.user_id == current_user["user_id"])
            .offset(skip)
            .limit(limit))
    
    result = await db.execute(stmt)
    uploads = result.scalars().all()
    
    return [
        {
            "id": u.id,
            "filename": u.filename,
            "file_size": u.file_size,
            "row_count": u.row_count,
            "columns": json.loads(u.columns),
            "data_summary": json.loads(u.data_summary),
            "uploaded_at": u.uploaded_at
        }
        for u in uploads
    ]

@router.get("/uploads/{upload_id}/preview", response_model=DataPreview)
async def get_data_preview(
    upload_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = Query(100, ge=1, le=1000)
):
    """Get preview of uploaded data"""
    
    # Verify user owns this upload
    stmt = select(DataUpload).where(
        DataUpload.id == upload_id,
        DataUpload.user_id == current_user["user_id"]
    )
    result = await db.execute(stmt)
    upload = result.scalar_one_or_none()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Upload not found"
        )
    
    try:
        # Read cleaned CSV
        cleaned_file_path = Path(upload.file_path).with_stem(
            Path(upload.file_path).stem + "_cleaned"
        )
        
        if not cleaned_file_path.exists():
            cleaned_file_path = Path(upload.file_path)
        
        df = pd.read_csv(cleaned_file_path, nrows=limit)
        
        data_types = {col: str(df[col].dtype) for col in df.columns}
        rows = df.head(limit).to_dict('records')
        
        quality_report = json.loads(upload.data_summary)
        
        return {
            "total_rows": upload.row_count,
            "columns": json.loads(upload.columns),
            "data_types": data_types,
            "rows": rows,
            "data_quality_report": quality_report
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reading data: {str(e)}"
        )

@router.get("/uploads/{upload_id}/statistics")
async def get_data_statistics(
    upload_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get statistical summary of uploaded data"""
    
    # Verify user owns this upload
    stmt = select(DataUpload).where(
        DataUpload.id == upload_id,
        DataUpload.user_id == current_user["user_id"]
    )
    result = await db.execute(stmt)
    upload = result.scalar_one_or_none()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Upload not found"
        )
    
    try:
        # Read cleaned CSV
        cleaned_file_path = Path(upload.file_path).with_stem(
            Path(upload.file_path).stem + "_cleaned"
        )
        
        if not cleaned_file_path.exists():
            cleaned_file_path = Path(upload.file_path)
        
        df = pd.read_csv(cleaned_file_path)
        
        # Calculate statistics
        numeric_df = df.select_dtypes(include=['number'])
        
        stats = {}
        for col in numeric_df.columns:
            stats[col] = {
                "mean": float(numeric_df[col].mean()),
                "std": float(numeric_df[col].std()),
                "min": float(numeric_df[col].min()),
                "25%": float(numeric_df[col].quantile(0.25)),
                "50%": float(numeric_df[col].quantile(0.50)),
                "75%": float(numeric_df[col].quantile(0.75)),
                "max": float(numeric_df[col].max()),
                "count": int(numeric_df[col].count())
            }
        
        return {
            "upload_id": upload_id,
            "filename": upload.filename,
            "statistics": stats
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating statistics: {str(e)}"
        )