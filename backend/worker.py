#!/usr/bin/env python3
"""
Celery worker startup script for video processing
Run this to start the Celery worker: python worker.py
"""

from app.celery_app import celery_app

if __name__ == '__main__':
    celery_app.start()
