# Climate Data Platform - Setup Guide

## Prerequisites

- Docker and Docker Compose (recommended for easy deployment)
- OR Python 3.11+, Node.js 18+, npm

## Quick Start with Docker

### 1. Build and Run

```bash
docker-compose up --build
```

### 2. Access the Application

- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### 3. Test Account

Create a new account through the registration page or use:

- Username: `testuser`
- Password: `testpass123`

## Local Development Setup

### Backend Setup

1. **Navigate to backend directory**:

```bash
cd backend
```

2. **Create virtual environment**:

```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies**:

```bash
pip install -r requirements.txt
```

4. **Configure environment**:

```bash
# Copy .env to configure (already has defaults)
cat .env
```

5. **Run the server**:

```bash
uvicorn app.main:app --reload
```

Server runs at: http://localhost:8000

Access API docs at: http://localhost:8000/docs

### Frontend Setup

1. **Navigate to frontend directory**:

```bash
cd frontend
```

2. **Install dependencies**:

```bash
npm install
```

3. **Configure environment** (optional):

```bash
# Create .env.local if needed
echo "REACT_APP_API_URL=http://localhost:8000/api" > .env.local
```

4. **Run development server**:

```bash
npm run dev
```

Server runs at: http://localhost:3000

## Data Preparation

### For CSV Data Testing

1. Prepare a CSV file with structure like:

```csv
Model,scenario,region,year,value
1,scenario1,region1,2020,100.5
1,scenario1,region1,2021,105.3
```

2. Upload via the interface at `/data/upload`

3. View processed data with cleaning report

### For Raster Data Testing

1. Use the provided sample: `https://s3.iiasa.ac.at/accelerator-prod/demo/user-uploads/sample_raster.nc`

2. Or provide your own NetCDF/GeoTIFF URL

3. Upload via the interface at `/data/upload` (Raster tab)

## File Structure Explanation

```
climate/codebase/
├── backend/
│   ├── app/
│   │   ├── routes/          # API endpoints
│   │   ├── main.py          # FastAPI app
│   │   ├── models.py        # Database models
│   │   ├── security.py      # Auth logic
│   │   ├── data_processing.py  # Data cleaning
│   │   └── raster_processing.py # Raster handling
│   ├── requirements.txt
│   ├── .env                 # Configuration
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/             # API client functions
│   │   ├── store/           # Zustand state
│   │   ├── components/      # Reusable components
│   │   ├── pages/           # Page components
│   │   └── index.css        # Tailwind CSS
│   ├── package.json
│   ├── vite.config.ts
│   └── Dockerfile
├── docker-compose.yml       # Multi-container setup
├── README.md               # Main documentation
└── parsed.txt              # Sample dataset
```

## Environment Variables

### Backend (.env)

```env
# Database
DATABASE_URL=sqlite+aiosqlite:///./climate_data.db

# Security
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# File Upload
UPLOAD_DIR=./uploads
MAX_FILE_SIZE_MB=50

# App
DEBUG=True
```

### Frontend (.env.local or docker-compose)

```env
REACT_APP_API_URL=http://localhost:8000/api
```

## Testing the Application

### 1. Authentication Flow

- Register: Go to /register
- Create account with email
- System generates JWT token
- Token stored in localStorage

### 2. Data Upload

- Click "Upload Data"
- Choose CSV or Raster tab
- CSV: Drag and drop or select file
- Raster: Paste URL
- Wait for processing

### 3. Data Visualization

- Dashboard shows all uploads
- Click "View Details" on any upload
- See cleaning steps applied
- Explore statistics and preview

### 4. Raster Visualization

- Click "View Map" on raster data
- Interactive map with heatmap overlay
- Toggle layers and time indices
- View statistics

## Common Issues

### Issue: "Connection refused" on localhost

**Solution**: Ensure both services are running:

```bash
# Check if backend is running
curl http://localhost:8000/health

# Check if frontend is running
curl http://localhost:3000
```

### Issue: File upload fails

**Solution**:

1. Check file size (max 50MB)
2. Verify file format (CSV/TXT for data, URL for raster)
3. Check server logs: `docker logs climate-backend`

### Issue: Map not displaying

**Solution**:

1. Check browser console for errors
2. Verify raster file format (NetCDF/GeoTIFF)
3. Check server logs for processing errors

### Issue: Database locked

**Solution**:

```bash
# Remove database and restart
rm backend/climate_data.db
docker-compose restart backend
```

## Production Deployment

### Important Security Changes

1. **Change Secret Key**:

```python
# In backend/.env
SECRET_KEY=generate-a-strong-random-key-here
```

2. **Use PostgreSQL instead of SQLite**:

```python
DATABASE_URL=postgresql+asyncpg://user:password@host/dbname
```

3. **Enable HTTPS**:

```yaml
# In docker-compose.yml
environment:
  - SECURE_COOKIES=true
```

4. **Set proper CORS**:

```python
# In backend/app/main.py
CORS_ORIGINS=["https://yourdomain.com"]
```

### Deployment Steps

1. Build production Docker image:

```bash
docker build -t climate-platform:latest ./backend
docker build -t climate-frontend:latest ./frontend
```

2. Push to registry:

```bash
docker push your-registry/climate-platform:latest
```

3. Deploy with orchestration:

```bash
# Kubernetes, ECS, or similar
kubectl apply -f deployment.yaml
```

## Monitoring and Logging

### Backend Logs

```bash
docker logs climate-backend -f
```

### Frontend Logs

```bash
docker logs climate-frontend -f
```

### Database Backup

```bash
# SQLite backup
docker exec climate-backend cp climate_data.db /app/uploads/backup.db
```

## Performance Optimization

### Frontend

```bash
# Build for production
npm run build

# Check bundle size
npm run build -- --analyze
```

### Backend

```bash
# Profile API endpoints
# Use FastAPI's built-in profiling or external tools

# Check database queries
# Enable SQLAlchemy echo in development
```

## Further Documentation

- FastAPI: https://fastapi.tiangolo.com/
- React: https://react.dev/
- Leaflet.js: https://leafletjs.com/
- Pandas: https://pandas.pydata.org/
- xarray: https://xarray.dev/

## Support

For issues:

1. Check logs: `docker logs <container-name>`
2. Review README.md for design decisions
3. Check API documentation at `/docs`
4. Enable DEBUG=True for detailed error messages
