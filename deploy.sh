#!/bin/bash

# HackRx Query System Deployment Script

set -e

echo "🚀 HackRx Query System Deployment"
echo "=================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Check for required environment variables
if [ -z "$DEEPSEEK_API_KEY" ]; then
    echo "⚠️  Warning: DEEPSEEK_API_KEY environment variable is not set."
    echo "   The system will not work without a valid DeepSeek API key."
    echo "   Set it with: export DEEPSEEK_API_KEY=your-api-key"
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads logs

# Build and start the services
echo "🔨 Building Docker image..."
docker-compose build

echo "🚀 Starting services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check if the service is running
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Service is running successfully!"
    echo ""
    echo "🌐 API Endpoints:"
    echo "   Health Check: http://localhost:8000/health"
    echo "   API Documentation: http://localhost:8000/docs"
    echo "   Main Endpoint: http://localhost:8000/api/v1/hackrx/run"
    echo ""
    echo "🔑 Authentication:"
    echo "   Use Bearer token: ${API_TOKEN:-hackrx-demo-token}"
    echo ""
    echo "📊 View logs with: docker-compose logs -f"
    echo "🛑 Stop services with: docker-compose down"
else
    echo "❌ Service failed to start. Check logs with: docker-compose logs"
    exit 1
fi

