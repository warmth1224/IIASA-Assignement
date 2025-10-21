# Climate Data Visualization Platform

A production-ready web application for uploading, processing, visualizing, and analyzing climate and time-series data with support for both tabular (CSV) and raster (NetCDF/GeoTIFF) datasets.

## 🎯 Features

### Data Upload & Processing

- **CSV/TXT Upload**: Upload time-series tabular data with automatic cleaning
- **Raster Data Integration**: Support for NetCDF (.nc) and GeoTIFF (.tif) files from URLs
- **Automatic Data Cleaning**:
  - Missing header detection and generation
  - Inconsistent date format standardization
  - Mixed unit normalization (e.g., °F to °C)
  - Missing value handling (forward-fill)
  - Duplicate row removal
  - Type inference and conversion

### Data Visualization

- **Time-Series Charts**: Interactive line and bar charts for tabular data
- **Spatial Maps**: Raster data visualization using Leaflet.js with heatmap overlays
- **Layer Comparison**: Compare different raster layers or time steps
- **Statistical Analysis**: Comprehensive data quality reports and statistics

### Access Control

- **JWT Authentication**: Secure token-based authentication
- **User Management**: Register, login, and session management
- **Per-User Data Isolation**: Each user can only access their own uploads

### Clean Architecture

- Separation of concerns with dedicated modules for each functionality
- Async/await patterns for non-blocking operations
- Type-safe implementation with TypeScript and Python type hints
- Containerized deployment with Docker Compose

## 🏗️ Architecture

### Backend (FastAPI + Python)

```
backend/
├── app/
│   ├── main.py              # Application entry point
│   ├── config.py            # Configuration management
│   ├── models.py            # Database models
│   ├── database.py          # Database setup and session management
│   ├── schemas.py           # Pydantic validation schemas
│   ├── security.py          # JWT and password hashing
│   ├── data_processing.py   # CSV cleaning and standardization
│   ├── raster_processing.py # Raster data handling
│   └── routes/
│       ├── auth.py          # Authentication endpoints
│       ├── data.py          # Data management endpoints
│       └── raster.py        # Raster data endpoints
├── requirements.txt         # Python dependencies
├── Dockerfile              # Container configuration
└── .env                    # Environment variables
```

**Key Technologies**:

- **FastAPI**: Modern async web framework with automatic OpenAPI documentation
- **SQLAlchemy**: Async ORM for database operations
- **Pydantic**: Data validation and serialization
- **python-jose**: JWT token handling
- **pandas**: Data processing and analysis
- **xarray**: Raster data handling
- **rasterio**: GeoTIFF support

### Frontend (React + TypeScript)

```
frontend/
├── src/
│   ├── api/
│   │   ├── client.ts        # Axios instance with interceptors
│   │   ├── auth.ts          # Authentication API calls
│   │   ├── data.ts          # Data management API calls
│   │   └── raster.ts        # Raster data API calls
│   ├── store/
│   │   ├── authStore.ts     # Authentication state management
│   │   └── dataStore.ts     # Data state management
│   ├── components/
│   │   ├── ProtectedRoute.tsx   # Route protection wrapper
│   │   └── Navbar.tsx           # Navigation component
│   ├── pages/
│   │   ├── Login.tsx            # Login page
│   │   ├── Register.tsx         # Registration page
│   │   ├── Dashboard.tsx        # Main dashboard
│   │   ├── DataUpload.tsx       # Upload interface
│   │   ├── DataVisualization.tsx # Tabular data visualization
│   │   └── RasterVisualization.tsx # Raster data visualization
│   ├── App.tsx              # Main app component
│   ├── main.tsx             # React entry point
│   └── index.css            # Global styles
├── package.json             # Dependencies
├── tsconfig.json            # TypeScript configuration
├── vite.config.ts           # Vite configuration
├── tailwind.config.js       # Tailwind CSS configuration
├── Dockerfile              # Container configuration
└── index.html              # HTML template
```

**Key Technologies**:

- **React 18**: UI library with hooks
- **React Router**: Client-side routing
- **TypeScript**: Type safety
- **Axios**: HTTP client with interceptors
- **Zustand**: Lightweight state management
- **Chart.js + react-chartjs-2**: Data visualization
- **Leaflet + react-leaflet**: Map visualization
- **Tailwind CSS**: Utility-first styling

### Database

SQLite with async support for:

- User accounts
- Data upload metadata
- Raster upload metadata

## 📋 Design Decisions

### 1. **Data Cleaning Strategy**

**Decision**: Automatic cleaning with detailed logging rather than manual configuration

**Rationale**:

- Reduces user friction for data preparation
- Provides transparency through cleaning logs
- Handles common climate data issues automatically

**Implementation**:

```python
# DataCleaner class handles:
- Header detection (first row as data vs headers)
- Date format standardization (ISO 8601)
- Unit normalization (Celsius conversion)
- Missing value handling (forward-fill for time-series)
- Type inference for numeric columns
```

### 2. **Raster Data Handling**

**Decision**: Stream-based processing with URL loading instead of file uploads

**Rationale**:

- Handles large files without server storage limitations
- Supports cloud-hosted datasets (e.g., S3)
- Efficient memory usage for large NetCDF files

**Trade-off**: Requires network connectivity to data source

### 3. **Authentication**

**Decision**: JWT tokens with local storage on frontend

**Rationale**:

- Stateless backend (easier scaling)
- Works with REST API
- Can be extended to OAuth2

**Security Considerations**:

- Tokens stored in localStorage (vulnerable to XSS)
- In production: use httpOnly cookies or secure token storage
- Change SECRET_KEY in production
- Use HTTPS in production

### 4. **State Management**

**Decision**: Zustand for simplicity instead of Redux

**Rationale**:

- Minimal boilerplate
- Better for medium-complexity apps
- Excellent TypeScript support
- Smaller bundle size

### 5. **Visualization Approach**

**Decision**: Canvas-based heatmap rendering for raster data

**Rationale**:

- Better performance than SVG for large pixel grids
- Direct browser rendering without external visualization libraries
- Allows custom colormaps

**Alternative**: Could use Deck.gl or Mapbox for advanced spatial analysis

## 🔄 Data Flow

### CSV Upload & Cleaning Flow

```
1. User uploads CSV file
2. Backend receives file → validates size/format
3. DataCleaner processes:
   - Detects/fixes headers
   - Standardizes dates
   - Normalizes units
   - Handles missing values
   - Generates quality report
4. Cleaned data saved to disk
5. Metadata stored in database
6. Frontend displays results with before/after comparison
```

### Raster Data Flow

```
1. User provides URL to raster file
2. Backend downloads file
3. RasterProcessor loads with xarray/rasterio
4. Extracts metadata (bounds, CRS, layers)
5. Stores reference in database
6. Frontend requests specific layers
7. Backend extracts and converts to array format
8. Frontend renders heatmap with canvas
```

## ⚙️ Configuration

### Backend Environment Variables

```env
DATABASE_URL=sqlite+aiosqlite:///./climate_data.db
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
UPLOAD_DIR=./uploads
MAX_FILE_SIZE_MB=50
DEBUG=True
```

### Frontend Environment Variables

```env
REACT_APP_API_URL=http://localhost:8000/api
```

## 🚀 Deployment

### Local Development

1. **Backend**:

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

2. **Frontend**:

```bash
cd frontend
npm install
npm run dev
```

### Docker Deployment

```bash
docker-compose up --build
```

Services:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Production Considerations

1. **Security**:

   - Use environment variables for secrets
   - Enable HTTPS/TLS
   - Use httpOnly cookies for auth tokens
   - Implement rate limiting
   - Add CORS validation

2. **Performance**:

   - Use reverse proxy (nginx)
   - Enable gzip compression
   - Implement caching headers
   - Use CDN for static assets

3. **Scaling**:
   - Use managed database (PostgreSQL)
   - Implement horizontal scaling with load balancing
   - Consider async task queue (Celery) for large files
   - Use S3/cloud storage for file uploads

## 📊 API Endpoints

### Authentication

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user

### Data Management

- `POST /api/data/upload` - Upload CSV file
- `GET /api/data/uploads` - List user's uploads
- `GET /api/data/uploads/{id}/preview` - Get data preview
- `GET /api/data/uploads/{id}/statistics` - Get statistics

### Raster Data

- `POST /api/raster/upload` - Upload raster from URL
- `GET /api/raster/uploads` - List user's raster uploads
- `GET /api/raster/uploads/{id}/metadata` - Get metadata
- `GET /api/raster/uploads/{id}/layer/{name}` - Get layer data
- `GET /api/raster/uploads/{id}/compare` - Compare layers
- `GET /api/raster/uploads/{id}/timeseries` - Extract time series

## 🧪 Data Cleaning Examples

### Example 1: Forest Inventory Data

```
Input: Mixed headers, inconsistent units (ha, hectares), missing values
Processing:
  - Detect and fix headers
  - Standardize area units to hectares
  - Forward-fill missing year values
  - Remove duplicates
Output: Clean, normalized dataset with quality report
```

### Example 2: Climate Model Output

```
Input: NetCDF with temporal dimensions, multiple variables
Processing:
  - Extract spatial and temporal metadata
  - Handle nodata values
  - Generate statistics per layer
Output: Accessible layer data with bounds and statistics
```

## 🔮 Future Enhancements

1. **Advanced Analytics**:

   - Time-series decomposition (trend, seasonality)
   - Anomaly detection
   - Correlation analysis

2. **Data Export**:

   - GeoJSON export for raster data
   - Excel export with charts
   - API for programmatic access

3. **Collaboration**:

   - Share datasets with other users
   - Collaborative annotations
   - Data versioning

4. **Extended Format Support**:

   - HDF5 files
   - GRIB format (weather data)
   - Shapefile import

5. **Performance**:
   - Tile-based raster rendering
   - Lazy loading for large datasets
   - Server-side aggregation for statistics

## 🤝 Contributing

When extending this application:

1. **Keep architecture clean**: Maintain separation of concerns
2. **Add type hints**: Use TypeScript/Python types
3. **Document changes**: Update this README
4. **Test data cleaning**: Add test cases for edge cases
5. **Handle errors gracefully**: Provide user-friendly messages

## 📝 Notes

### Data Quality Assumptions

- Date columns are either parsed by pandas or identified by name
- Numeric data uses "." as decimal separator
- Missing data appears as NaN, None, or empty cells
- First row contains either headers or data (not metadata)

### Raster Data Assumptions

- Files follow standard NetCDF/GeoTIFF conventions
- Latitude/longitude coordinates are named 'lat', 'lon', or standard CF names
- Single or multiple bands with proper metadata

### Performance Characteristics

- CSV: Handles files up to 50MB (configurable)
- Raster: Processes layers with ~10,000 x 10,000 pixels
- Database: SQLite suitable for single-user/development; upgrade to PostgreSQL for production

## 📄 License

This project is provided as-is for educational and commercial use.

## 🆘 Support

For issues or questions:

1. Check API documentation at `/docs` (Swagger UI)
2. Review data quality reports for upload issues
3. Check browser console for frontend errors
4. Review server logs in Docker container
