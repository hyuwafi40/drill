#!/bin/bash
set -e

echo "🚀 Starting build process..."
echo "📦 Collecting static files..."
python manage.py collectstatic --noinput
echo "✅ Build completed successfully."