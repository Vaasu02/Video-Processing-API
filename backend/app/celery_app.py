from celery import Celery
from app.config import settings
from app.database import SessionLocal
from app.services.video_service import VideoService
from app.services.job_service import JobService
from app.schemas import TrimRequest, QualityRequest
import os

# Create Celery app
celery_app = Celery(
    "video_processing",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=['app.celery_app']
)

# Configure Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    # Windows-specific settings
    worker_pool='solo',  # Use solo pool for Windows compatibility
    worker_concurrency=1,  # Single worker process
)


@celery_app.task(bind=True)
def process_video_upload(self, video_id: int, job_id: str):
    """Async task to process video upload"""
    db = SessionLocal()
    try:
        job_service = JobService(db)
        job = job_service.get_job(job_id)
        
        if not job:
            return {"error": "Job not found"}
        
        # Update job status to processing
        job_service.update_job_status(job_id, "processing")
        
        # Get video info and mark as processed
        video_service = VideoService(db)
        video = video_service.get_video(video_id)
        
        if video:
            video.is_processed = True
            db.commit()
            
            # Update job status to completed
            job_service.update_job_status(
                job_id, 
                "completed", 
                result_path=video.file_path
            )
            
            return {"status": "completed", "video_id": video_id}
        else:
            job_service.update_job_status(
                job_id, 
                "failed", 
                error_message="Video not found"
            )
            return {"error": "Video not found"}
            
    except Exception as e:
        job_service.update_job_status(
            job_id, 
            "failed", 
            error_message=str(e)
        )
        return {"error": str(e)}
    finally:
        db.close()


@celery_app.task(bind=True)
def process_video_trim(self, trim_request_data: dict, job_id: str):
    """Async task to process video trimming"""
    db = SessionLocal()
    try:
        job_service = JobService(db)
        job = job_service.get_job(job_id)
        
        if not job:
            return {"error": "Job not found"}
        
        # Update job status to processing
        job_service.update_job_status(job_id, "processing")
        
        # Create trim request object
        trim_request = TrimRequest(**trim_request_data)
        
        # Process trim
        video_service = VideoService(db)
        trimmed_video = video_service.trim_video(trim_request)
        
        # Update job status to completed
        job_service.update_job_status(
            job_id, 
            "completed", 
            result_path=trimmed_video.file_path
        )
        
        return {"status": "completed", "trimmed_video_id": trimmed_video.id}
        
    except Exception as e:
        job_service.update_job_status(
            job_id, 
            "failed", 
            error_message=str(e)
        )
        return {"error": str(e)}
    finally:
        db.close()


@celery_app.task(bind=True)
def process_quality_generation(self, video_id: int, qualities: list, job_id: str):
    """Async task to process quality generation"""
    db = SessionLocal()
    try:
        job_service = JobService(db)
        job = job_service.get_job(job_id)
        
        if not job:
            return {"error": "Job not found"}
        
        # Update job status to processing
        job_service.update_job_status(job_id, "processing")
        
        # Process quality generation
        video_service = VideoService(db)
        quality_videos = video_service.generate_quality_versions(video_id, qualities)
        
        # For multiple qualities, we'll return the first one as the main result
        # In a real implementation, you might want to handle this differently
        result_path = quality_videos[0].file_path if quality_videos else None
        
        # Update job status to completed
        job_service.update_job_status(
            job_id, 
            "completed", 
            result_path=result_path
        )
        
        return {
            "status": "completed", 
            "quality_videos": [qv.id for qv in quality_videos]
        }
        
    except Exception as e:
        job_service.update_job_status(
            job_id, 
            "failed", 
            error_message=str(e)
        )
        return {"error": str(e)}
    finally:
        db.close()
