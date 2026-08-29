#!/usr/bin/env bash
# Hotel Management System - Startup Script
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Check Python dependencies
python -c "import flask" 2>/dev/null || {
    echo "Installing dependencies..."
    pip install -r requirements.txt
}

# Initialize database if needed
if [ ! -f hotel_management.db ]; then
    echo "Initializing database..."
    python -c "from app import create_app; create_app()"
    echo "Database ready."
fi

echo "Starting Hotel Management System..."
echo "Open http://localhost:5000 in your browser."
echo "Press Ctrl+C to stop."
python app.py
