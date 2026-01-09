#!/bin/bash
# Quick start script for development

set -e

echo "🚀 Starting NEXA Development Environment..."
echo ""

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ docker-compose is not installed"
    exit 1
fi

# Start services
echo "📦 Starting Docker services..."
docker-compose up -d postgres redis

echo "⏳ Waiting for services to be ready..."
sleep 5

# Apply migrations
echo "📦 Applying migrations..."
cd backend
alembic upgrade head

# Create superadmin
echo "👤 Creating superadmin..."
python scripts/create_superadmin.py

echo ""
echo "✅ Setup complete!"
echo ""
echo "🎉 NEXA is ready for development!"
echo ""
echo "To start the backend:"
echo "  cd backend && uvicorn app.main:app --reload"
echo ""
echo "API Docs: http://localhost:8001/api/v1/docs"
echo ""
