#!/bin/bash

# Delhi Flood Dashboard - Complete Setup Script
# For macOS/Linux

set -e  # Exit on error

echo "🚀 Delhi Flood Dashboard - Automated Setup"
echo "==========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running from correct directory
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo -e "${RED}❌ Error: Please run this script from the Hack4Delhi directory${NC}"
    exit 1
fi

# Step 1: Check Prerequisites
echo "📋 Step 1: Checking prerequisites..."
echo "------------------------------------"

# Check PostgreSQL
if ! command -v psql &> /dev/null; then
    echo -e "${RED}❌ PostgreSQL not found${NC}"
    echo "Install with: brew install postgresql postgis"
    exit 1
else
    echo -e "${GREEN}✅ PostgreSQL found${NC}"
fi

# Check Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 not found${NC}"
    exit 1
else
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✅ $PYTHON_VERSION found${NC}"
fi

# Check Node.js
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js not found${NC}"
    echo "Install from: https://nodejs.org/"
    exit 1
else
    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✅ Node.js $NODE_VERSION found${NC}"
fi

echo ""

# Step 2: Database Setup
echo "🗄️  Step 2: Setting up database..."
echo "------------------------------------"

# Start PostgreSQL if not running
if ! pgrep -x postgres > /dev/null; then
    echo "Starting PostgreSQL..."
    brew services start postgresql
    sleep 3
fi

# Create database (drop if exists for clean setup)
echo "Creating database delhi_flood_db..."
dropdb delhi_flood_db 2>/dev/null || true
createdb delhi_flood_db

# Enable PostGIS
echo "Enabling PostGIS extension..."
psql delhi_flood_db -c "CREATE EXTENSION IF NOT EXISTS postgis;" > /dev/null

# Load schema
echo "Loading database schema..."
psql delhi_flood_db < backend/schema.sql > /dev/null

echo -e "${GREEN}✅ Database setup complete${NC}"
echo ""

# Step 3: Backend Setup
echo "🐍 Step 3: Setting up Python backend..."
echo "------------------------------------"

cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

# Create .env file
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
fi

# Populate database with sample data
echo "Populating database with sample data..."
python populate_db.py

# Train ML model
echo "Training ML model..."
python ml/model.py

echo -e "${GREEN}✅ Backend setup complete${NC}"

cd ..
echo ""

# Step 4: Frontend Setup
echo "⚛️  Step 4: Setting up React frontend..."
echo "------------------------------------"

cd frontend

# Install dependencies
echo "Installing Node.js dependencies (this may take a minute)..."
npm install --silent

echo -e "${GREEN}✅ Frontend setup complete${NC}"

cd ..
echo ""

# Step 5: Final Instructions
echo "🎉 Setup Complete!"
echo "===================="
echo ""
echo "To start the application:"
echo ""
echo -e "${YELLOW}Terminal 1 (Backend):${NC}"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python app.py"
echo ""
echo -e "${YELLOW}Terminal 2 (Frontend):${NC}"
echo "  cd frontend"
echo "  npm start"
echo ""
echo -e "${GREEN}Then open: http://localhost:3000${NC}"
echo ""
echo "📚 Documentation:"
echo "  - README.md         - Full documentation"
echo "  - QUICKSTART.md     - Quick start guide"
echo "  - ARCHITECTURE.md   - Technical details"
echo "  - PROJECT_SUMMARY.md - Demo preparation"
echo ""
echo "Good luck with your hackathon! 🚀"
