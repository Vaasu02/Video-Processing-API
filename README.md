# Video Processing API

A comprehensive FastAPI backend for video processing with upload, trimming, overlays, watermarking, and quality conversion capabilities.

## 🎯 Features

### Level 1 - Upload & Metadata
- ✅ Video upload API
- ✅ Metadata storage (filename, duration, size, upload_time)
- ✅ List uploaded videos
- ✅ Download original videos

### Level 2 - Trimming API
- ✅ Video trimming with start/end timestamps
- ✅ Trimmed video storage and download
- ✅ Link back to original video

### Level 3 - Overlays & Watermarking
- ✅ Text overlays with positioning and timing
- ✅ Image overlays with positioning and timing
- ✅ Video overlays with positioning and timing
- ✅ Watermark support
- ✅ Support for different Indian languages (bonus)

### Level 4 - Async Job Queue
- ✅ Asynchronous video processing
- ✅ Job status tracking
- ✅ Result retrieval

### Level 5 - Multiple Output Qualities
- ✅ Generate multiple video qualities (1080p, 720p, 480p)
- ✅ Quality-specific downloads
- ✅ Store all versions in database

## 🛠️ Tech Stack

- **Backend**: FastAPI
- **Database**: PostgreSQL
- **Video Processing**: FFmpeg
- **Async Processing**: Celery + Redis
- **ORM**: SQLAlchemy
- **Migrations**: Alembic

## 📋 Prerequisites

Before running the application, ensure you have the following installed:

1. **Python 3.8+**
2. **PostgreSQL** (running on localhost:5432)
3. **Redis** (running on localhost:6379)
4. **FFmpeg** (for video processing)

### Installing FFmpeg

#### Windows:
```bash
# Using Chocolatey
choco install ffmpeg

# Or download from https://ffmpeg.org/download.html
```

#### macOS:
```bash
# Using Homebrew
brew install ffmpeg
```

#### Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install ffmpeg
```

## 🚀 Setup Instructions

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd video-processing-api
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 4. Database Setup

#### Create PostgreSQL Database
```sql
-- Connect to PostgreSQL as superuser
CREATE DATABASE video_processing_db;
CREATE USER video_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE video_processing_db TO video_user;
```

#### Configure Environment Variables
```bash
# Copy the example environment file
cp env.example .env

# Edit .env with your database credentials
DATABASE_URL=postgresql://video_user:your_password@localhost:5432/video_processing_db
REDIS_URL=redis://localhost:6379/0
```

### 5. Run Database Migrations
```bash
# Initialize Alembic (if not already done)
alembic init alembic

# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

### 6. Start Redis Server
```bash
# Windows (if installed via Chocolatey)
redis-server

# macOS (if installed via Homebrew)
brew services start redis

# Linux
sudo systemctl start redis
```

### 7. Start the Application

#### Start the API Server
```bash
# Development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using the main.py file
python app/main.py
```

#### Start the Celery Worker (for async processing)
```bash
# Windows (recommended)
python -m celery -A app.celery_app worker --loglevel=info --pool=solo

# Or use the batch script
start_worker.bat

# Linux/macOS
chmod +x start_worker.sh
./start_worker.sh

# Or directly with Celery
celery -A app.celery_app worker --loglevel=info --pool=solo
```

## 📚 API Documentation

Once the server is running, you can access:

- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🧪 Testing the API

### 1. Upload a Video
```bash
curl -X POST "http://localhost:8000/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_video.mp4"
```

### 2. List Videos
```bash
curl -X GET "http://localhost:8000/videos" \
  -H "accept: application/json"
```

### 3. Trim a Video
```bash
curl -X POST "http://localhost:8000/trim" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "video_id": 1,
    "start_time": 10.0,
    "end_time": 30.0
  }'
```

### 4. Add Text Overlay
```bash
curl -X POST "http://localhost:8000/videos/1/overlays/text" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Hello World!",
    "position_x": 100,
    "position_y": 100,
    "start_time": 0.0,
    "end_time": 10.0,
    "font_size": 24,
    "font_color": "white"
  }'
```

### 5. Generate Quality Versions (Async)
```bash
curl -X POST "http://localhost:8000/videos/1/qualities" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "video_id": 1,
    "qualities": ["1080p", "720p", "480p"]
  }'
```

### 6. Check Job Status
```bash
curl -X GET "http://localhost:8000/status/{job_id}" \
  -H "accept: application/json"
```

### 7. Download Job Result
```bash
curl -X GET "http://localhost:8000/result/{job_id}" \
  -H "accept: application/json" \
  --output processed_video.mp4
```

## 📁 Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database connection
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   └── services/
│       ├── __init__.py
│       ├── video_service.py # Video processing logic
│       └── job_service.py   # Job management
├── alembic/                 # Database migrations
├── uploads/                 # Uploaded video files
├── processed/               # Processed video files
├── temp/                    # Temporary files
├── requirements.txt         # Python dependencies
├── env.example             # Environment variables template
└── alembic.ini             # Alembic configuration
```

## 🐳 Docker Setup 

### Quick Start with Docker

1. **Build and run with Docker Compose:**
```bash
cd backend
docker-compose up --build
```

2. **Run database migrations:**
```bash
docker-compose exec app alembic upgrade head
```

3. **Start Celery worker (in another terminal):**
```bash
docker-compose exec app celery -A app.celery_app worker --loglevel=info --pool=solo
```

4. **Access the application:**
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Docker Files

The project includes:
- `Dockerfile` - Multi-stage build with FFmpeg
- `docker-compose.yml` - Complete stack (app, postgres, redis)
- `.dockerignore` - Optimized build context

### Manual Docker Commands

```bash
# Build the image
docker build -t video-processing-api .

# Run the container
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:pass@host:5432/db \
  -e REDIS_URL=redis://host:6379/0 \
  video-processing-api
```

## 🧪 Testing

### Run Tests
```bash
# Install test dependencies
pip install pytest pytest-cov pytest-asyncio httpx

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test types
pytest tests/test_models.py -v  # Unit tests
pytest tests/test_api.py -v     # Integration tests
```

### Test Coverage
- Unit tests for models and services
- Integration tests for API endpoints
- Mocked external dependencies (FFmpeg, database)
- Test database with SQLite for fast execution

## ☁️ Cloud Deployment

### GitHub Actions CI/CD
The project includes a complete CI/CD pipeline:
- Automated testing on push/PR
- Docker image building and pushing
- Automated deployment to production

### Kubernetes Deployment
```bash
# Deploy to Kubernetes
kubectl apply -f k8s/deployment.yaml

# Check deployment status
kubectl get pods -l app=video-processing-api
```

### Production Deployment
```bash
# Set environment variables
export POSTGRES_PASSWORD=your_secure_password
export POSTGRES_USER=video_user
export POSTGRES_DB=video_processing_db

# Deploy with Docker Compose
chmod +x scripts/deploy.sh
./scripts/deploy.sh production
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://username:password@localhost:5432/video_processing_db` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `UPLOAD_DIR` | Directory for uploaded files | `./uploads` |
| `PROCESSED_DIR` | Directory for processed files | `./processed` |
| `TEMP_DIR` | Directory for temporary files | `./temp` |
| `MAX_FILE_SIZE` | Maximum file size in bytes | `524288000` (500MB) |
| `API_HOST` | API host address | `0.0.0.0` |
| `API_PORT` | API port | `8000` |

## 🚨 Troubleshooting

### Common Issues

1. **FFmpeg not found**
   - Ensure FFmpeg is installed and in your PATH
   - Test with: `ffmpeg -version`

2. **Database connection errors**
   - Verify PostgreSQL is running
   - Check database credentials in `.env`
   - Ensure database exists

3. **Redis connection errors**
   - Verify Redis is running
   - Check Redis URL in `.env`

4. **File permission errors**
   - Ensure upload/processed directories exist and are writable
   - Check file permissions

### Logs
Check application logs for detailed error messages:
```bash
# If running with uvicorn
uvicorn app.main:app --reload --log-level debug
```

## 📝 API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/upload` | Upload video file |
| GET | `/videos` | List all videos |
| GET | `/videos/{id}` | Get video details |
| GET | `/videos/{id}/download` | Download original video |
| POST | `/trim` | Trim video |
| GET | `/trimmed/{id}/download` | Download trimmed video |
| POST | `/videos/{id}/overlays/text` | Add text overlay |
| POST | `/videos/{id}/overlays/image` | Add image overlay |
| POST | `/videos/{id}/overlays/video` | Add video overlay |
| GET | `/videos/{id}/overlays` | Get video overlays |
| POST | `/videos/{id}/qualities` | Generate quality versions (async) |
| GET | `/qualities/{id}/download` | Download quality version |
| GET | `/videos/{id}/qualities` | Get video qualities |
| GET | `/status/{job_id}` | Get job status |
| GET | `/result/{job_id}` | Download job result |
| GET | `/health` | Health check |



