#!/usr/bin/env python3
"""
Simple script to run the Video Processing API
"""

import uvicorn
from app.config import settings

if __name__ == "__main__":
    print("🎥 Starting Video Processing API...")
    print(f"📡 Server will be available at: http://{settings.api_host}:{settings.api_port}")
    print(f"📚 API Documentation: http://{settings.api_host}:{settings.api_port}/docs")
    print(f"🔧 ReDoc Documentation: http://{settings.api_host}:{settings.api_port}/redoc")
    print("=" * 60)
    
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level="info"
    )
