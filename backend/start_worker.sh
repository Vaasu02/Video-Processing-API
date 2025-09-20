#!/bin/bash
echo "Starting Celery worker for video processing..."
python -m celery -A app.celery_app worker --loglevel=info --pool=solo
