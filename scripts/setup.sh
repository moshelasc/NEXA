#!/bin/bash
# Setup script for NEXA backend

set -e

echo "🚀 Starting NEXA Backend Setup..."

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL..."
while ! nc -z localhost 5432; do
  sleep 1
done
echo "✅ PostgreSQL is ready!"

# Wait for Redis to be ready
echo "⏳ Waiting for Redis..."
while ! nc -z localhost 6379; do
  sleep 1
done
echo "✅ Redis is ready!"

# Apply database migrations
echo "📦 Applying database migrations..."
cd /app/backend
alembic upgrade head
echo "✅ Migrations applied!"

# Create superadmin user (if needed)
echo "👤 Creating superadmin user..."
python scripts/create_superadmin.py
echo "✅ Setup complete!"

echo ""
echo "🎉 NEXA Backend is ready!"
echo "📝 API Docs: http://localhost:8001/api/v1/docs"
echo ""
