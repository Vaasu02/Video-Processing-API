import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import json

class TestVideoUploadAPI:
    def test_upload_video_success(self, client: TestClient, sample_video_file):
        with open(sample_video_file, "rb") as f:
            response = client.post(
                "/upload",
                files={"file": ("test.mp4", f, "video/mp4")}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert "video_id" in data
        assert "job_id" in data
        assert data["message"] == "Video uploaded successfully"

    def test_upload_invalid_file_type(self, client: TestClient):
        with open("test.txt", "w") as f:
            f.write("not a video")
        
        with open("test.txt", "rb") as f:
            response = client.post(
                "/upload",
                files={"file": ("test.txt", f, "text/plain")}
            )
        
        assert response.status_code == 400
        assert "File type" in response.json()["detail"]

    def test_list_videos(self, client: TestClient):
        response = client.get("/videos")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_video_by_id(self, client: TestClient):
        # First create a video
        with patch('app.services.video_service.VideoService.get_video_info') as mock_info:
            mock_info.return_value = {
                "duration": 10.0,
                "size": 1024,
                "width": 1920,
                "height": 1080,
                "format": "mp4"
            }
            
            with open("test.mp4", "wb") as f:
                f.write(b"dummy video")
            
            with open("test.mp4", "rb") as f:
                upload_response = client.post(
                    "/upload",
                    files={"file": ("test.mp4", f, "video/mp4")}
                )
            
            video_id = upload_response.json()["video_id"]
            
            # Now get the video
            response = client.get(f"/videos/{video_id}")
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == video_id

class TestTrimmingAPI:
    def test_trim_video(self, client: TestClient):
        # Mock video exists
        with patch('app.services.video_service.VideoService.get_video') as mock_get_video:
            mock_video = MagicMock()
            mock_video.id = 1
            mock_get_video.return_value = mock_video
            
            response = client.post(
                "/trim",
                json={
                    "video_id": 1,
                    "start_time": 0.0,
                    "end_time": 5.0
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "job_id" in data
            assert data["job_type"] == "trim"

    def test_trim_nonexistent_video(self, client: TestClient):
        with patch('app.services.video_service.VideoService.get_video') as mock_get_video:
            mock_get_video.return_value = None
            
            response = client.post(
                "/trim",
                json={
                    "video_id": 999,
                    "start_time": 0.0,
                    "end_time": 5.0
                }
            )
            
            assert response.status_code == 404

class TestOverlayAPI:
    def test_add_text_overlay(self, client: TestClient):
        with patch('app.services.video_service.VideoService.get_video') as mock_get_video:
            mock_video = MagicMock()
            mock_video.id = 1
            mock_get_video.return_value = mock_video
            
            response = client.post(
                "/videos/1/overlays/text",
                json={
                    "content": "Hello World",
                    "position_x": 100,
                    "position_y": 100,
                    "start_time": 0.0,
                    "end_time": 10.0,
                    "font_size": 24,
                    "font_color": "white"
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["overlay_type"] == "text"
            assert data["content"] == "Hello World"

    def test_get_video_overlays(self, client: TestClient):
        response = client.get("/videos/1/overlays")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

class TestQualityAPI:
    def test_generate_qualities(self, client: TestClient):
        with patch('app.services.video_service.VideoService.get_video') as mock_get_video:
            mock_video = MagicMock()
            mock_video.id = 1
            mock_get_video.return_value = mock_video
            
            response = client.post(
                "/videos/1/qualities",
                json={
                    "video_id": 1,
                    "qualities": ["1080p", "720p", "480p"]
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "job_id" in data
            assert data["job_type"] == "quality"

class TestJobAPI:
    def test_get_job_status(self, client: TestClient):
        # Create a job first
        with patch('app.services.job_service.JobService.get_job') as mock_get_job:
            mock_job = MagicMock()
            mock_job.job_id = "test-job-123"
            mock_job.status = "completed"
            mock_get_job.return_value = mock_job
            
            response = client.get("/status/test-job-123")
            assert response.status_code == 200
            data = response.json()
            assert data["job_id"] == "test-job-123"
            assert data["status"] == "completed"

    def test_get_nonexistent_job_status(self, client: TestClient):
        with patch('app.services.job_service.JobService.get_job') as mock_get_job:
            mock_get_job.return_value = None
            
            response = client.get("/status/nonexistent-job")
            assert response.status_code == 404

class TestHealthAPI:
    def test_health_check(self, client: TestClient):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
