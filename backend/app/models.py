from sqlalchemy import Column, String, DateTime, Integer, Float, LargeBinary, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class DataUpload(Base):
    __tablename__ = "data_uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer)
    row_count = Column(Integer)
    columns = Column(Text)  # JSON string of column names
    data_summary = Column(Text)  # JSON string of summary stats
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
class RasterUpload(Base):
    __tablename__ = "raster_uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer)
    bounds = Column(Text)  # JSON string of bbox
    layers = Column(Text)  # JSON string of available layers
    metadata = Column(Text)  # JSON string of metadata
    uploaded_at = Column(DateTime, default=datetime.utcnow)