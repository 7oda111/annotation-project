#!/bin/bash

echo "🚀 Deploying AI Annotation Platform..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose down 2>/dev/null || docker compose down 2>/dev/null || true

# Build and start the application (without nginx)
echo "🔧 Building and starting AI Annotation Platform..."
if command -v docker-compose &> /dev/null; then
    docker-compose up -d ai-annotation-platform
else
    docker compose up -d ai-annotation-platform
fi

# Wait for the application to start
echo "⏳ Waiting for application to start..."
sleep 10

# Check if the application is running
echo "🔍 Checking application status..."
if command -v docker-compose &> /dev/null; then
    docker-compose ps
else
    docker compose ps
fi

# Test if the application is accessible
echo "🧪 Testing application accessibility..."
if curl -f -s http://localhost:2041/ > /dev/null; then
    echo "✅ Application is running successfully!"
    echo "🌐 Access your AI Annotation Platform at:"
    echo "   - API Documentation: http://localhost:2041/docs"
    echo "   - Health Check: http://localhost:2041/"
    echo ""
    echo "📚 Next steps:"
    echo "   - Place AI model files in data-science/src/static/models/"
    echo "   - Check logs: docker-compose logs -f ai-annotation-platform"
else
    echo "❌ Application is not responding. Check logs:"
    if command -v docker-compose &> /dev/null; then
        docker-compose logs ai-annotation-platform
    else
        docker compose logs ai-annotation-platform
    fi
fi