#!/bin/bash
# Setup script for Polymarket Scraper

cd "$(dirname "$0")"

echo "🔧 Setting up Polymarket Positions Scraper..."

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ python3 not found. Please install Python 3.8+"
    exit 1
fi

# Check python3-venv
if ! python3 -m venv --help >/dev/null 2>&1; then
    echo "📦 Installing python3-venv..."
    echo "109147" | sudo -S apt-get update -qq 2>/dev/null
    echo "109147" | sudo -S apt-get install -y python3-venv python3-full 2>/dev/null
fi

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "📥 Upgrading pip..."
pip install --upgrade pip >/dev/null 2>&1

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
playwright install chromium

echo "✅ Setup complete!"
echo ""
echo "To run the app:"
echo "  source venv/bin/activate"
echo "  streamlit run app.py"
echo ""
echo "Or use:"
echo "  ./run.sh"
echo "  ./quick-start.sh"

