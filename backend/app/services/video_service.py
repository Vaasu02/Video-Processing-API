import os
import uuid
import subprocess
import shutil
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models import Video, TrimmedVideo, VideoOverlay, VideoQuality, ProcessingJob
from app.schemas import VideoCreate, TrimRequest, TextOverlayCreate, ImageOverlayCreate, VideoOverlayCreate
from app.config import settings


class VideoService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_video_info(self, file_path: str) -> Dict[str, Any]:
        """Get video information using ffprobe"""
        try:
            cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                file_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            import json
            data = json.loads(result.stdout)
            
            # Find video stream
            video_stream = None
            for stream in data['streams']:
                if stream['codec_type'] == 'video':
                    video_stream = stream
                    break
            
            if not video_stream:
                raise ValueError("No video stream found")
            
            return {
                'duration': float(data['format']['duration']),
                'size': int(data['format']['size']),
                'width': int(video_stream['width']),
                'height': int(video_stream['height']),
                'format': data['format']['format_name'].split(',')[0]
            }
        except Exception as e:
            raise ValueError(f"Error getting video info: {str(e)}")
    
    def create_video(self, video_data: VideoCreate) -> Video:
        """Create a new video record"""
        video = Video(**video_data.model_dump())
        self.db.add(video)
        self.db.commit()
        self.db.refresh(video)
        return video
    
    def get_video(self, video_id: int) -> Optional[Video]:
        """Get video by ID"""
        return self.db.query(Video).filter(Video.id == video_id).first()
    
    def get_all_videos(self) -> list[Video]:
        """Get all videos"""
        return self.db.query(Video).all()
    
    def trim_video(self, trim_request: TrimRequest) -> TrimmedVideo:
        """Trim video using ffmpeg"""
        original_video = self.get_video(trim_request.video_id)
        if not original_video:
            raise ValueError("Video not found")
        
        # Generate output filename
        output_filename = f"trimmed_{uuid.uuid4().hex}.mp4"
        output_path = os.path.join(settings.processed_dir, output_filename)
        
        # Calculate duration
        duration = trim_request.end_time - trim_request.start_time
        
        # FFmpeg command for trimming
        cmd = [
            'ffmpeg',
            '-i', original_video.file_path,
            '-ss', str(trim_request.start_time),
            '-t', str(duration),
            '-c', 'copy',  # Copy without re-encoding for speed
            '-avoid_negative_ts', 'make_zero',
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            
            # Get file size
            file_size = os.path.getsize(output_path)
            
            # Create trimmed video record
            trimmed_video = TrimmedVideo(
                original_video_id=trim_request.video_id,
                start_time=trim_request.start_time,
                end_time=trim_request.end_time,
                file_path=output_path,
                file_size=file_size,
                duration=duration
            )
            
            self.db.add(trimmed_video)
            self.db.commit()
            self.db.refresh(trimmed_video)
            
            return trimmed_video
            
        except subprocess.CalledProcessError as e:
            # Clean up failed output file
            if os.path.exists(output_path):
                os.remove(output_path)
            raise ValueError(f"FFmpeg error: {e.stderr.decode()}")
    
    def add_text_overlay(self, video_id: int, overlay_data: TextOverlayCreate) -> VideoOverlay:
        """Add text overlay to video"""
        video = self.get_video(video_id)
        if not video:
            raise ValueError("Video not found")
        
        # Create overlay record
        overlay = VideoOverlay(
            video_id=video_id,
            overlay_type=overlay_data.overlay_type,
            content=overlay_data.content,
            position_x=overlay_data.position_x,
            position_y=overlay_data.position_y,
            start_time=overlay_data.start_time,
            end_time=overlay_data.end_time,
            width=overlay_data.width,
            height=overlay_data.height,
            opacity=overlay_data.opacity,
            font_size=overlay_data.font_size,
            font_color=overlay_data.font_color,
            font_family=overlay_data.font_family
        )
        
        self.db.add(overlay)
        self.db.commit()
        self.db.refresh(overlay)
        
        return overlay
    
    def add_image_overlay(self, video_id: int, overlay_data: ImageOverlayCreate) -> VideoOverlay:
        """Add image overlay to video"""
        video = self.get_video(video_id)
        if not video:
            raise ValueError("Video not found")
        
        # Create overlay record
        overlay = VideoOverlay(
            video_id=video_id,
            overlay_type=overlay_data.overlay_type,
            file_path=overlay_data.file_path,
            position_x=overlay_data.position_x,
            position_y=overlay_data.position_y,
            start_time=overlay_data.start_time,
            end_time=overlay_data.end_time,
            width=overlay_data.width,
            height=overlay_data.height,
            opacity=overlay_data.opacity
        )
        
        self.db.add(overlay)
        self.db.commit()
        self.db.refresh(overlay)
        
        return overlay
    
    def add_video_overlay(self, video_id: int, overlay_data: VideoOverlayCreate) -> VideoOverlay:
        """Add video overlay to video"""
        video = self.get_video(video_id)
        if not video:
            raise ValueError("Video not found")
        
        # Create overlay record
        overlay = VideoOverlay(
            video_id=video_id,
            overlay_type=overlay_data.overlay_type,
            file_path=overlay_data.file_path,
            position_x=overlay_data.position_x,
            position_y=overlay_data.position_y,
            start_time=overlay_data.start_time,
            end_time=overlay_data.end_time,
            width=overlay_data.width,
            height=overlay_data.height,
            opacity=overlay_data.opacity
        )
        
        self.db.add(overlay)
        self.db.commit()
        self.db.refresh(overlay)
        
        return overlay
    
    def generate_quality_versions(self, video_id: int, qualities: list[str]) -> list[VideoQuality]:
        """Generate multiple quality versions of a video"""
        video = self.get_video(video_id)
        if not video:
            raise ValueError("Video not found")
        
        quality_configs = {
            "1080p": {"resolution": "1920x1080", "bitrate": "2000k"},
            "720p": {"resolution": "1280x720", "bitrate": "1000k"},
            "480p": {"resolution": "854x480", "bitrate": "500k"}
        }
        
        created_qualities = []
        
        for quality in qualities:
            if quality not in quality_configs:
                continue
                
            config = quality_configs[quality]
            output_filename = f"{video_id}_{quality}_{uuid.uuid4().hex}.mp4"
            output_path = os.path.join(settings.processed_dir, output_filename)
            
            # FFmpeg command for quality conversion
            cmd = [
                'ffmpeg',
                '-i', video.file_path,
                '-vf', f'scale={config["resolution"]}',
                '-b:v', config["bitrate"],
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-preset', 'medium',
                output_path
            ]
            
            try:
                subprocess.run(cmd, check=True, capture_output=True)
                
                # Get file size
                file_size = os.path.getsize(output_path)
                
                # Create quality record
                video_quality = VideoQuality(
                    video_id=video_id,
                    quality=quality,
                    resolution=config["resolution"],
                    file_path=output_path,
                    file_size=file_size,
                    bitrate=config["bitrate"]
                )
                
                self.db.add(video_quality)
                created_qualities.append(video_quality)
                
            except subprocess.CalledProcessError as e:
                # Clean up failed output file
                if os.path.exists(output_path):
                    os.remove(output_path)
                raise ValueError(f"FFmpeg error for {quality}: {e.stderr.decode()}")
        
        self.db.commit()
        
        # Refresh all created qualities
        for quality in created_qualities:
            self.db.refresh(quality)
        
        return created_qualities
