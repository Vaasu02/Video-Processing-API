import pytest
from unittest.mock import patch, MagicMock
from app.services.video_service import VideoService
from app.services.job_service import JobService
from app.schemas import VideoCreate, TrimRequest, TextOverlayCreate

class TestVideoService:
    def test_get_video_info(self, test_db):
        service = VideoService(test_db)
        
        with patch('subprocess.run') as mock_run:
            mock_result = MagicMock()
            mock_result.stdout = '''
            {
                "format": {
                    "duration": "10.5",
                    "size": "1024"
                },
                "streams": [
                    {
                        "codec_type": "video",
                        "width": 1920,
                        "height": 1080
                    }
                ]
            }
            '''
            mock_result.check_returncode.return_value = None
            mock_run.return_value = mock_result
            
            info = service.get_video_info("/tmp/test.mp4")
            
            assert info["duration"] == 10.5
            assert info["size"] == 1024
            assert info["width"] == 1920
            assert info["height"] == 1080

    def test_create_video(self, test_db):
        service = VideoService(test_db)
        
        video_data = VideoCreate(
            filename="test.mp4",
            original_filename="test.mp4",
            file_path="/tmp/test.mp4",
            file_size=1024,
            duration=10.5,
            width=1920,
            height=1080,
            format="mp4"
        )
        
        video = service.create_video(video_data)
        
        assert video.id is not None
        assert video.filename == "test.mp4"
        assert video.duration == 10.5

    def test_trim_video(self, test_db):
        service = VideoService(test_db)
        
        # Create a video first
        video_data = VideoCreate(
            filename="test.mp4",
            original_filename="test.mp4",
            file_path="/tmp/test.mp4",
            file_size=1024,
            duration=10.5
        )
        video = service.create_video(video_data)
        
        trim_request = TrimRequest(
            video_id=video.id,
            start_time=0.0,
            end_time=5.0
        )
        
        with patch('subprocess.run') as mock_run:
            mock_run.return_value = MagicMock()
            
            with patch('os.path.getsize') as mock_size:
                mock_size.return_value = 512
                
                trimmed = service.trim_video(trim_request)
                
                assert trimmed.original_video_id == video.id
                assert trimmed.start_time == 0.0
                assert trimmed.end_time == 5.0
                assert trimmed.duration == 5.0

    def test_add_text_overlay(self, test_db):
        service = VideoService(test_db)
        
        # Create a video first
        video_data = VideoCreate(
            filename="test.mp4",
            original_filename="test.mp4",
            file_path="/tmp/test.mp4",
            file_size=1024,
            duration=10.5
        )
        video = service.create_video(video_data)
        
        overlay_data = TextOverlayCreate(
            content="Hello World",
            position_x=100,
            position_y=100,
            start_time=0.0,
            end_time=10.0,
            font_size=24,
            font_color="white"
        )
        
        overlay = service.add_text_overlay(video.id, overlay_data)
        
        assert overlay.video_id == video.id
        assert overlay.overlay_type == "text"
        assert overlay.content == "Hello World"
        assert overlay.font_size == 24

class TestJobService:
    def test_create_job(self, test_db):
        service = JobService(test_db)
        
        job = service.create_job(
            video_id=1,
            job_type="upload",
            parameters={"test": "data"}
        )
        
        assert job.job_id is not None
        assert job.video_id == 1
        assert job.job_type == "upload"
        assert job.status == "pending"
        assert job.parameters == {"test": "data"}

    def test_get_job(self, test_db):
        service = JobService(test_db)
        
        # Create a job first
        job = service.create_job(
            video_id=1,
            job_type="upload"
        )
        
        retrieved_job = service.get_job(job.job_id)
        
        assert retrieved_job is not None
        assert retrieved_job.job_id == job.job_id
        assert retrieved_job.job_type == "upload"

    def test_update_job_status(self, test_db):
        service = JobService(test_db)
        
        # Create a job first
        job = service.create_job(
            video_id=1,
            job_type="upload"
        )
        
        updated_job = service.update_job_status(
            job.job_id,
            "completed",
            result_path="/tmp/result.mp4"
        )
        
        assert updated_job.status == "completed"
        assert updated_job.result_path == "/tmp/result.mp4"
