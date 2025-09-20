from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Video(Base):
    __tablename__ = "videos"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)  # in bytes
    duration = Column(Float, nullable=False)  # in seconds
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    format = Column(String(50), nullable=True)
    upload_time = Column(DateTime(timezone=True), server_default=func.now())
    is_processed = Column(Boolean, default=False)
    
    # Relationships
    trimmed_videos = relationship("TrimmedVideo", back_populates="original_video")
    video_overlays = relationship("VideoOverlay", back_populates="video")
    video_qualities = relationship("VideoQuality", back_populates="video")
    processing_jobs = relationship("ProcessingJob", back_populates="video")


class TrimmedVideo(Base):
    __tablename__ = "trimmed_videos"
    
    id = Column(Integer, primary_key=True, index=True)
    original_video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    start_time = Column(Float, nullable=False)  # in seconds
    end_time = Column(Float, nullable=False)  # in seconds
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)
    duration = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    original_video = relationship("Video", back_populates="trimmed_videos")


class VideoOverlay(Base):
    __tablename__ = "video_overlays"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    overlay_type = Column(String(50), nullable=False)  # 'text', 'image', 'video'
    content = Column(Text, nullable=True)  # For text overlays
    file_path = Column(String(500), nullable=True)  # For image/video overlays
    position_x = Column(Integer, nullable=False, default=0)
    position_y = Column(Integer, nullable=False, default=0)
    start_time = Column(Float, nullable=False, default=0.0)
    end_time = Column(Float, nullable=True)  # None means until end of video
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    opacity = Column(Float, default=1.0)
    font_size = Column(Integer, nullable=True)  # For text overlays
    font_color = Column(String(20), default="white")  # For text overlays
    font_family = Column(String(100), nullable=True)  # For text overlays
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    video = relationship("Video", back_populates="video_overlays")


class VideoQuality(Base):
    __tablename__ = "video_qualities"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    quality = Column(String(20), nullable=False)  # '1080p', '720p', '480p'
    resolution = Column(String(20), nullable=False)  # '1920x1080', '1280x720', '854x480'
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)
    bitrate = Column(String(20), nullable=True)  # e.g., '2000k'
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    video = relationship("Video", back_populates="video_qualities")


class ProcessingJob(Base):
    __tablename__ = "processing_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(100), unique=True, nullable=False, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=True)
    job_type = Column(String(50), nullable=False)  # 'upload', 'trim', 'overlay', 'quality'
    status = Column(String(20), nullable=False, default="pending")  # 'pending', 'processing', 'completed', 'failed'
    parameters = Column(JSON, nullable=True)  # Store job parameters
    result_path = Column(String(500), nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    video = relationship("Video", back_populates="processing_jobs")
