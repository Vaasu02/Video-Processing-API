import pytest
from sqlalchemy.orm import Session
from app.models import Video, TrimmedVideo, VideoOverlay, VideoQuality, ProcessingJob
from datetime import datetime

class TestVideoModel:
    def test_create_video(self, test_db: Session):
        video = Video(
            filename="test.mp4",
            original_filename="test.mp4",
            file_path="/tmp/test.mp4",
            file_size=1024,
            duration=10.5,
            width=1920,
            height=1080,
            format="mp4"
        )
        test_db.add(video)
        test_db.commit()
        test_db.refresh(video)
        
        assert video.id is not None
        assert video.filename == "test.mp4"
        assert video.duration == 10.5
        assert video.is_processed == False

    def test_video_relationships(self, test_db: Session):
        # Create video
        video = Video(
            filename="test.mp4",
            original_filename="test.mp4",
            file_path="/tmp/test.mp4",
            file_size=1024,
            duration=10.5
        )
        test_db.add(video)
        test_db.commit()
        test_db.refresh(video)
        
        # Create trimmed video
        trimmed = TrimmedVideo(
            original_video_id=video.id,
            start_time=0.0,
            end_time=5.0,
            file_path="/tmp/trimmed.mp4",
            file_size=512,
            duration=5.0
        )
        test_db.add(trimmed)
        test_db.commit()
        
        # Test relationship
        assert len(video.trimmed_videos) == 1
        assert video.trimmed_videos[0].duration == 5.0

class TestProcessingJobModel:
    def test_create_job(self, test_db: Session):
        job = ProcessingJob(
            job_id="test-job-123",
            video_id=1,
            job_type="upload",
            status="pending",
            parameters={"test": "data"}
        )
        test_db.add(job)
        test_db.commit()
        test_db.refresh(job)
        
        assert job.id is not None
        assert job.job_id == "test-job-123"
        assert job.status == "pending"
        assert job.parameters == {"test": "data"}

class TestVideoOverlayModel:
    def test_create_text_overlay(self, test_db: Session):
        overlay = VideoOverlay(
            video_id=1,
            overlay_type="text",
            content="Hello World",
            position_x=100,
            position_y=100,
            start_time=0.0,
            end_time=10.0,
            font_size=24,
            font_color="white"
        )
        test_db.add(overlay)
        test_db.commit()
        test_db.refresh(overlay)
        
        assert overlay.id is not None
        assert overlay.overlay_type == "text"
        assert overlay.content == "Hello World"
        assert overlay.font_size == 24
