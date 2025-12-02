#!/bin/bash

# TikTok Shop Profit Tracker - Backend Setup Script
# This script automates the backend setup process

echo "🚀 Setting up TikTok Shop Profit Tracker Backend..."

# Check Python version
echo "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✅ Python $PYTHON_VERSION found"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Check if .env exists
if [ -f .env ]; then
    echo "✅ .env file already exists"
else
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your credentials"
fi

# Initialize database
echo "Would you like to initialize the database? (y/n)"
read -r response
if [[ "$response" == "y" ]]; then
    echo "Initializing database..."
    python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all(); print('✅ Database initialized')"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API credentials"
echo "2. Run: source venv/bin/activate"
echo "3. Run: python run.py"
echo ""
echo "Backend will be available at http://localhost:5000"

