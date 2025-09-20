from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import os
import uuid
import shutil

from app.database import get_db, engine
from app.models import Base
from app.schemas import (
    VideoResponse, TrimRequest, TrimmedVideoResponse,
    TextOverlayCreate, ImageOverlayCreate, VideoOverlayCreate,
    OverlayResponse, QualityRequest, VideoQualityResponse,
    JobResponse, UploadResponse
)
from app.services.video_service import VideoService
from app.services.job_service import JobService
from app.config import settings
from app.celery_app import process_video_upload, process_video_trim, process_quality_generation

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="Video Processing API",
    description="A comprehensive video processing platform with upload, trimming, overlays, and quality conversion",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Video Processing API", "version": "1.0.0"}


# Level 1 - Upload & Metadata
@app.post("/upload", response_model=UploadResponse)
async def upload_video(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a video file and store metadata"""
    
    # Validate file type
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in settings.allowed_video_formats:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file_extension} not allowed. Allowed types: {settings.allowed_video_formats}"
        )
    
    # Check file size
    if file.size and file.size > settings.max_file_size:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {settings.max_file_size} bytes"
        )
    
    # Generate unique filename
    unique_filename = f"{uuid.uuid4().hex}{file_extension}"
    file_path = os.path.join(settings.upload_dir, unique_filename)
    
    try:
        # Save uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Get video information
        video_service = VideoService(db)
        video_info = video_service.get_video_info(file_path)
        
        # Create video record
        from app.schemas import VideoCreate
        video_data = VideoCreate(
            filename=unique_filename,
            original_filename=file.filename,
            file_path=file_path,
            file_size=video_info["size"],
            duration=video_info["duration"],
            width=video_info["width"],
            height=video_info["height"],
            format=video_info["format"]
        )
        
        video = video_service.create_video(video_data)
        
        # Create async job for video processing
        job_service = JobService(db)
        job = job_service.create_job(
            video_id=video.id,
            job_type="upload",
            parameters={"filename": video.filename}
        )
        
        # Start async processing
        task = process_video_upload.delay(video.id, job.job_id)
        
        return UploadResponse(
            message="Video uploaded successfully",
            video_id=video.id,
            job_id=job.job_id
        )
        
    except Exception as e:
        # Clean up file if upload failed
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/videos", response_model=List[VideoResponse])
async def list_videos(db: Session = Depends(get_db)):
    """List all uploaded videos"""
    video_service = VideoService(db)
    videos = video_service.get_all_videos()
    return videos


@app.get("/videos/{video_id}", response_model=VideoResponse)
async def get_video(video_id: int, db: Session = Depends(get_db)):
    """Get specific video by ID"""
    video_service = VideoService(db)
    video = video_service.get_video(video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


@app.get("/videos/{video_id}/download")
async def download_video(video_id: int, db: Session = Depends(get_db)):
    """Download original video file"""
    video_service = VideoService(db)
    video = video_service.get_video(video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    if not os.path.exists(video.file_path):
        raise HTTPException(status_code=404, detail="Video file not found")
    
    return FileResponse(
        video.file_path,
        media_type="video/mp4",
        filename=video.original_filename
    )


# Level 2 - Trimming API
@app.post("/trim", response_model=JobResponse)
async def trim_video(trim_request: TrimRequest, db: Session = Depends(get_db)):
    """Trim a video between start and end timestamps (async)"""
    video_service = VideoService(db)
    
    # Verify video exists
    video = video_service.get_video(trim_request.video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    try:
        # Create async job for trimming
        job_service = JobService(db)
        job = job_service.create_job(
            video_id=trim_request.video_id,
            job_type="trim",
            parameters=trim_request.model_dump()
        )
        
        # Start async processing
        task = process_video_trim.delay(trim_request.model_dump(), job.job_id)
        
        return job_service.get_job_response(job)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/trimmed/{trimmed_id}/download")
async def download_trimmed_video(trimmed_id: int, db: Session = Depends(get_db)):
    """Download trimmed video file"""
    from app.models import TrimmedVideo
    
    trimmed_video = db.query(TrimmedVideo).filter(TrimmedVideo.id == trimmed_id).first()
    if not trimmed_video:
        raise HTTPException(status_code=404, detail="Trimmed video not found")
    
    if not os.path.exists(trimmed_video.file_path):
        raise HTTPException(status_code=404, detail="Trimmed video file not found")
    
    filename = f"trimmed_{trimmed_video.original_video_id}_{trimmed_id}.mp4"
    return FileResponse(
        trimmed_video.file_path,
        media_type="video/mp4",
        filename=filename
    )


# Level 3 - Overlays & Watermarking
@app.post("/videos/{video_id}/overlays/text", response_model=OverlayResponse)
async def add_text_overlay(
    video_id: int,
    overlay_data: TextOverlayCreate,
    db: Session = Depends(get_db)
):
    """Add text overlay to video"""
    video_service = VideoService(db)
    
    try:
        overlay = video_service.add_text_overlay(video_id, overlay_data)
        return overlay
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/videos/{video_id}/overlays/image", response_model=OverlayResponse)
async def add_image_overlay(
    video_id: int,
    overlay_data: ImageOverlayCreate,
    db: Session = Depends(get_db)
):
    """Add image overlay to video"""
    video_service = VideoService(db)
    
    try:
        overlay = video_service.add_image_overlay(video_id, overlay_data)
        return overlay
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/videos/{video_id}/overlays/video", response_model=OverlayResponse)
async def add_video_overlay(
    video_id: int,
    overlay_data: VideoOverlayCreate,
    db: Session = Depends(get_db)
):
    """Add video overlay to video"""
    video_service = VideoService(db)
    
    try:
        overlay = video_service.add_video_overlay(video_id, overlay_data)
        return overlay
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/videos/{video_id}/overlays", response_model=List[OverlayResponse])
async def get_video_overlays(video_id: int, db: Session = Depends(get_db)):
    """Get all overlays for a video"""
    from app.models import VideoOverlay
    
    overlays = db.query(VideoOverlay).filter(VideoOverlay.video_id == video_id).all()
    return overlays


# Level 5 - Multiple Output Qualities
@app.post("/videos/{video_id}/qualities", response_model=JobResponse)
async def generate_qualities(
    video_id: int,
    quality_request: QualityRequest,
    db: Session = Depends(get_db)
):
    """Generate multiple quality versions of a video (async)"""
    video_service = VideoService(db)
    
    # Verify video exists
    video = video_service.get_video(video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    try:
        # Create async job for quality generation
        job_service = JobService(db)
        job = job_service.create_job(
            video_id=video_id,
            job_type="quality",
            parameters={"qualities": quality_request.qualities}
        )
        
        # Start async processing
        task = process_quality_generation.delay(video_id, quality_request.qualities, job.job_id)
        
        return job_service.get_job_response(job)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/qualities/{quality_id}/download")
async def download_quality_video(quality_id: int, db: Session = Depends(get_db)):
    """Download specific quality version of video"""
    from app.models import VideoQuality
    
    quality = db.query(VideoQuality).filter(VideoQuality.id == quality_id).first()
    if not quality:
        raise HTTPException(status_code=404, detail="Quality version not found")
    
    if not os.path.exists(quality.file_path):
        raise HTTPException(status_code=404, detail="Quality video file not found")
    
    filename = f"{quality.video_id}_{quality.quality}.mp4"
    return FileResponse(
        quality.file_path,
        media_type="video/mp4",
        filename=filename
    )


@app.get("/videos/{video_id}/qualities", response_model=List[VideoQualityResponse])
async def get_video_qualities(video_id: int, db: Session = Depends(get_db)):
    """Get all quality versions for a video"""
    from app.models import VideoQuality
    
    qualities = db.query(VideoQuality).filter(VideoQuality.video_id == video_id).all()
    return qualities


# Level 4 - Async Job Queue
@app.get("/status/{job_id}", response_model=JobResponse)
async def get_job_status(job_id: str, db: Session = Depends(get_db)):
    """Get job status by job_id"""
    job_service = JobService(db)
    job = job_service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job_service.get_job_response(job)


@app.get("/result/{job_id}")
async def get_job_result(job_id: str, db: Session = Depends(get_db)):
    """Download processed video result by job_id"""
    job_service = JobService(db)
    job = job_service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.status != "completed":
        raise HTTPException(status_code=400, detail=f"Job not completed. Status: {job.status}")
    
    if not job.result_path or not os.path.exists(job.result_path):
        raise HTTPException(status_code=404, detail="Result file not found")
    
    return FileResponse(
        job.result_path,
        media_type="video/mp4",
        filename=f"processed_{job_id}.mp4"
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Video Processing API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.api_host, port=settings.api_port)
