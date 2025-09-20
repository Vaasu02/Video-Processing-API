from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# Video schemas
class VideoBase(BaseModel):
    filename: str
    original_filename: str
    file_size: int
    duration: float
    width: Optional[int] = None
    height: Optional[int] = None
    format: Optional[str] = None


class VideoCreate(VideoBase):
    file_path: str


class VideoResponse(VideoBase):
    id: int
    upload_time: datetime
    is_processed: bool
    
    class Config:
        from_attributes = True


# Trimmed Video schemas
class TrimRequest(BaseModel):
    video_id: int
    start_time: float = Field(..., ge=0, description="Start time in seconds")
    end_time: float = Field(..., gt=0, description="End time in seconds")


class TrimmedVideoResponse(BaseModel):
    id: int
    original_video_id: int
    start_time: float
    end_time: float
    file_path: str
    file_size: int
    duration: float
    created_at: datetime
    
    class Config:
        from_attributes = True


# Overlay schemas
class OverlayBase(BaseModel):
    overlay_type: str = Field(..., pattern="^(text|image|video)$")
    position_x: int = Field(default=0, ge=0)
    position_y: int = Field(default=0, ge=0)
    start_time: float = Field(default=0.0, ge=0)
    end_time: Optional[float] = Field(None, gt=0)
    width: Optional[int] = Field(None, gt=0)
    height: Optional[int] = Field(None, gt=0)
    opacity: float = Field(default=1.0, ge=0.0, le=1.0)


class TextOverlayCreate(OverlayBase):
    overlay_type: str = "text"
    content: str = Field(..., min_length=1)
    font_size: Optional[int] = Field(24, gt=0)
    font_color: str = Field("white")
    font_family: Optional[str] = None


class ImageOverlayCreate(OverlayBase):
    overlay_type: str = "image"
    file_path: str


class VideoOverlayCreate(OverlayBase):
    overlay_type: str = "video"
    file_path: str


class OverlayResponse(BaseModel):
    id: int
    video_id: int
    overlay_type: str
    content: Optional[str] = None
    file_path: Optional[str] = None
    position_x: int
    position_y: int
    start_time: float
    end_time: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None
    opacity: float
    font_size: Optional[int] = None
    font_color: Optional[str] = None
    font_family: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# Quality schemas
class QualityRequest(BaseModel):
    video_id: int
    qualities: List[str] = Field(default=["1080p", "720p", "480p"])


class VideoQualityResponse(BaseModel):
    id: int
    video_id: int
    quality: str
    resolution: str
    file_path: str
    file_size: int
    bitrate: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# Job schemas
class JobResponse(BaseModel):
    job_id: str
    video_id: Optional[int] = None
    job_type: str
    status: str
    parameters: Optional[dict] = None
    result_path: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# Upload response
class UploadResponse(BaseModel):
    message: str
    video_id: int
    job_id: Optional[str] = None
