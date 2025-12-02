#!/bin/bash

# TikTok Shop Profit Tracker - Frontend Setup Script
# This script automates the frontend setup process

echo "🚀 Setting up TikTok Shop Profit Tracker Frontend..."

# Check Node.js version
echo "Checking Node.js version..."
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+"
    exit 1
fi

NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
echo "✅ Node.js v$NODE_VERSION found"

# Check if node_modules exists
if [ -d "node_modules" ]; then
    echo "✅ node_modules already exists"
    echo "Would you like to reinstall dependencies? (y/n)"
    read -r response
    if [[ "$response" == "y" ]]; then
        echo "Removing node_modules..."
        rm -rf node_modules package-lock.json
        echo "Installing dependencies..."
        npm install
    fi
else
    echo "Installing dependencies..."
    npm install
fi

# Check if .env exists
if [ -f .env ]; then
    echo "✅ .env file already exists"
else
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your credentials"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API URL and Stripe key"
echo "2. Run: npm start"
echo ""
echo "Frontend will be available at http://localhost:3000"

