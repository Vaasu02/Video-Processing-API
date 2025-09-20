import uuid
from typing import Optional
from sqlalchemy.orm import Session
from app.models import ProcessingJob
from app.schemas import JobResponse


class JobService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_job(self, video_id: Optional[int], job_type: str, parameters: Optional[dict] = None) -> ProcessingJob:
        """Create a new processing job"""
        job_id = str(uuid.uuid4())
        
        job = ProcessingJob(
            job_id=job_id,
            video_id=video_id,
            job_type=job_type,
            status="pending",
            parameters=parameters
        )
        
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        
        return job
    
    def get_job(self, job_id: str) -> Optional[ProcessingJob]:
        """Get job by job_id"""
        return self.db.query(ProcessingJob).filter(ProcessingJob.job_id == job_id).first()
    
    def update_job_status(self, job_id: str, status: str, result_path: Optional[str] = None, error_message: Optional[str] = None) -> Optional[ProcessingJob]:
        """Update job status"""
        job = self.get_job(job_id)
        if not job:
            return None
        
        job.status = status
        if result_path:
            job.result_path = result_path
        if error_message:
            job.error_message = error_message
        
        self.db.commit()
        self.db.refresh(job)
        
        return job
    
    def get_job_response(self, job: ProcessingJob) -> JobResponse:
        """Convert job model to response schema"""
        return JobResponse(
            job_id=job.job_id,
            video_id=job.video_id,
            job_type=job.job_type,
            status=job.status,
            parameters=job.parameters,
            result_path=job.result_path,
            error_message=job.error_message,
            created_at=job.created_at,
            updated_at=job.updated_at
        )
