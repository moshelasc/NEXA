#!/bin/bash
# Apply database migrations

set -e

echo "📦 Applying database migrations..."
cd /app/backend

# Check if database is ready
while ! pg_isready -h localhost -p 5432 -U nexa_user; do
  echo "⏳ Waiting for PostgreSQL..."
  sleep 2
done

echo "✅ PostgreSQL is ready!"

# Run migrations
alembic upgrade head

echo "✅ Migrations applied successfully!"
