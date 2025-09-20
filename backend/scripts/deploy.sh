#!/bin/bash

# Video Processing API Deployment Script
set -e

echo "🚀 Starting deployment of Video Processing API..."

# Configuration
ENVIRONMENT=${1:-production}
DOCKER_USERNAME=${DOCKER_USERNAME:-"your-username"}
IMAGE_TAG=${IMAGE_TAG:-"latest"}

echo "📋 Deployment Configuration:"
echo "  Environment: $ENVIRONMENT"
echo "  Docker Username: $DOCKER_USERNAME"
echo "  Image Tag: $IMAGE_TAG"

# Check if required environment variables are set
if [ -z "$POSTGRES_PASSWORD" ]; then
    echo "❌ Error: POSTGRES_PASSWORD environment variable is required"
    exit 1
fi

if [ -z "$POSTGRES_USER" ]; then
    echo "❌ Error: POSTGRES_USER environment variable is required"
    exit 1
fi

if [ -z "$POSTGRES_DB" ]; then
    echo "❌ Error: POSTGRES_DB environment variable is required"
    exit 1
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p uploads processed temp logs

# Set permissions
echo "🔐 Setting permissions..."
chmod 755 uploads processed temp logs

# Build Docker image
echo "🔨 Building Docker image..."
docker build -t $DOCKER_USERNAME/video-processing-api:$IMAGE_TAG .

# Run database migrations
echo "🗄️ Running database migrations..."
docker-compose -f docker-compose.prod.yml exec -T postgres psql -U $POSTGRES_USER -d $POSTGRES_DB -c "SELECT 1;" || {
    echo "📊 Starting services for migration..."
    docker-compose -f docker-compose.prod.yml up -d postgres redis
    
    echo "⏳ Waiting for database to be ready..."
    sleep 10
    
    echo "🔄 Running migrations..."
    docker-compose -f docker-compose.prod.yml run --rm app alembic upgrade head
}

# Deploy services
echo "🚀 Deploying services..."
docker-compose -f docker-compose.prod.yml up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be healthy..."
sleep 15

# Health check
echo "🏥 Performing health check..."
for i in {1..30}; do
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ Health check passed!"
        break
    fi
    echo "⏳ Waiting for API to be ready... ($i/30)"
    sleep 2
done

# Show running services
echo "📊 Running services:"
docker-compose -f docker-compose.prod.yml ps

echo "🎉 Deployment completed successfully!"
echo "🌐 API is available at: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo "📋 To view logs: docker-compose -f docker-compose.prod.yml logs -f"
