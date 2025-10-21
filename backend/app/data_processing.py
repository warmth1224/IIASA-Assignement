"""
Data cleaning and processing utilities
Handles missing headers, inconsistent formats, mixed units, etc.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, List
from datetime import datetime
import re
import json

class DataCleaner:
    """
    Cleans and standardizes time-series data
    
    Handles:
    - Missing/inconsistent headers
    - Date format standardization
    - Unit conversion and normalization
    - Missing values
    - Data type inference
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.original_df = df.copy()
        self.cleaning_log = []
    
    def detect_and_fix_headers(self) -> 'DataCleaner':
        """Detect and fix missing or malformed headers"""
        if self.df.empty:
            self.cleaning_log.append("Dataset is empty")
            return self
        
        # Check if first row looks like headers
        first_row = self.df.iloc[0]
        if self._looks_like_data(first_row):
            # First row is data, generate headers
            new_headers = [f"column_{i}" for i in range(len(self.df.columns))]
            self.df.columns = new_headers
            self.cleaning_log.append(f"Generated headers: {new_headers}")
        
        # Clean header names
        self.df.columns = self.df.columns.str.strip()
        self.df.columns = self.df.columns.str.lower()
        self.df.columns = self.df.columns.str.replace(' ', '_', regex=False)
        
        self.cleaning_log.append("Headers standardized")
        return self
    
    def standardize_dates(self, date_columns: List[str] = None) -> 'DataCleaner':
        """Standardize date columns to ISO format"""
        if date_columns is None:
            # Auto-detect date columns
            date_columns = self._detect_date_columns()
        
        for col in date_columns:
            if col not in self.df.columns:
                continue
            
            try:
                # Try parsing with pandas
                self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
                self.cleaning_log.append(f"Standardized date column: {col}")
            except Exception as e:
                self.cleaning_log.append(f"Failed to standardize {col}: {str(e)}")
        
        return self
    
    def normalize_units(self, unit_mappings: Dict[str, str] = None) -> 'DataCleaner':
        """
        Normalize units in data
        
        Default mappings for common climate data units:
        - Temperature: Celsius (convert °F to °C)
        - Area: hectares (ha)
        - Stock/biomass: metric tonnes (t)
        """
        if unit_mappings is None:
            unit_mappings = {
                'fahrenheit': ('temperature', self._celsius),
                'degrees_f': ('temperature', self._celsius),
                '°f': ('temperature', self._celsius),
            }
        
        for col in self.df.columns:
            if 'unit' in col.lower() or 'unit' in str(self.df[col].iloc[0]).lower():
                continue  # Skip unit description columns
            
            # Try to detect and convert
            if 'temperature' in col.lower() or 'temp' in col.lower():
                # Check if values look like Fahrenheit
                if self.df[col].max() > 100:
                    self.df[col] = self.df[col].apply(self._celsius)
                    self.cleaning_log.append(f"Converted {col} from °F to °C")
        
        return self
    
    def handle_missing_values(self, strategy: str = 'forward_fill') -> 'DataCleaner':
        """
        Handle missing values
        
        Strategies:
        - forward_fill: Forward fill (useful for time-series)
        - drop: Remove rows with missing values
        - mean: Fill with column mean
        """
        if strategy == 'drop':
            self.df = self.df.dropna()
            self.cleaning_log.append(f"Dropped {len(self.original_df) - len(self.df)} rows with missing values")
        
        elif strategy == 'forward_fill':
            numeric_cols = self.df.select_dtypes(include=[np.number]).columns
            self.df[numeric_cols] = self.df[numeric_cols].fillna(method='ffill')
            self.df[numeric_cols] = self.df[numeric_cols].fillna(method='bfill')
            self.cleaning_log.append("Applied forward/backward fill for missing values")
        
        elif strategy == 'mean':
            numeric_cols = self.df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                self.df[col].fillna(self.df[col].mean(), inplace=True)
            self.cleaning_log.append("Filled missing values with column means")
        
        return self
    
    def infer_and_convert_types(self) -> 'DataCleaner':
        """Infer and convert data types"""
        for col in self.df.columns:
            if self.df[col].dtype == 'object':
                # Try to convert to numeric
                try:
                    self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
                    non_null_count = self.df[col].notna().sum()
                    if non_null_count > len(self.df) * 0.8:  # At least 80% convertible
                        self.cleaning_log.append(f"Converted {col} to numeric")
                except:
                    pass
        
        return self
    
    def remove_duplicates(self, subset: List[str] = None) -> 'DataCleaner':
        """Remove duplicate rows"""
        original_count = len(self.df)
        self.df = self.df.drop_duplicates(subset=subset)
        removed = original_count - len(self.df)
        if removed > 0:
            self.cleaning_log.append(f"Removed {removed} duplicate rows")
        
        return self
    
    def get_data_quality_report(self) -> Dict[str, Any]:
        """Generate data quality report"""
        report = {
            "total_rows": len(self.df),
            "total_columns": len(self.df.columns),
            "columns": list(self.df.columns),
            "data_types": {col: str(self.df[col].dtype) for col in self.df.columns},
            "missing_values": {
                col: int(self.df[col].isna().sum()) 
                for col in self.df.columns
            },
            "missing_percentage": {
                col: float(self.df[col].isna().sum() / len(self.df) * 100)
                for col in self.df.columns
            },
            "numeric_summary": {},
            "cleaning_steps": self.cleaning_log
        }
        
        # Add numeric summary
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            report["numeric_summary"][col] = {
                "min": float(self.df[col].min()),
                "max": float(self.df[col].max()),
                "mean": float(self.df[col].mean()),
                "std": float(self.df[col].std()),
                "median": float(self.df[col].median())
            }
        
        return report
    
    def get_cleaned_data(self) -> pd.DataFrame:
        """Return cleaned dataframe"""
        return self.df
    
    # Helper methods
    def _looks_like_data(self, row) -> bool:
        """Check if a row looks like data rather than headers"""
        numeric_count = sum(1 for val in row if isinstance(val, (int, float)) or 
                          (isinstance(val, str) and self._is_numeric(val)))
        return numeric_count > len(row) * 0.5
    
    def _is_numeric(self, val: str) -> bool:
        """Check if string is numeric"""
        try:
            float(val)
            return True
        except:
            return False
    
    def _detect_date_columns(self) -> List[str]:
        """Auto-detect date columns"""
        date_cols = []
        date_keywords = ['date', 'time', 'year', 'month', 'day']
        for col in self.df.columns:
            if any(keyword in col.lower() for keyword in date_keywords):
                date_cols.append(col)
        return date_cols
    
    def _celsius(self, fahrenheit: float) -> float:
        """Convert Fahrenheit to Celsius"""
        if pd.isna(fahrenheit):
            return fahrenheit
        return (fahrenheit - 32) * 5 / 9


def clean_csv_data(file_path: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Main function to clean CSV data
    
    Returns:
        Tuple of (cleaned_dataframe, quality_report)
    """
    # Read CSV with flexible parsing
    df = pd.read_csv(
        file_path,
        dtype_backend='numpy_nullable',
        on_bad_lines='skip'
    )
    
    # Apply cleaning
    cleaner = DataCleaner(df)
    cleaned_df = (cleaner
                  .detect_and_fix_headers()
                  .standardize_dates()
                  .normalize_units()
                  .infer_and_convert_types()
                  .remove_duplicates()
                  .handle_missing_values('forward_fill')
                  .get_cleaned_data())
    
    report = cleaner.get_data_quality_report()
    
    return cleaned_df, report