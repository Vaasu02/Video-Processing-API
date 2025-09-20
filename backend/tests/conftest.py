import pytest
import tempfile
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base
from app.models import Video, ProcessingJob

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def test_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client(test_db):
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def sample_video_file():
    # Create a temporary video file for testing
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp_file:
        # Write some dummy data
        tmp_file.write(b"dummy video content")
        tmp_file.flush()
        yield tmp_file.name
    os.unlink(tmp_file.name)

@pytest.fixture
def sample_video_data():
    return {
        "filename": "test_video.mp4",
        "original_filename": "test_video.mp4",
        "file_path": "/tmp/test_video.mp4",
        "file_size": 1024,
        "duration": 10.5,
        "width": 1920,
        "height": 1080,
        "format": "mp4"
    }
