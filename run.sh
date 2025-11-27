#!/bin/bash
# Run script for Polymarket Scraper

cd "$(dirname "$0")"

# Check if venv exists, if not run setup
if [ ! -d "venv" ]; then
    echo "⚠️  Виртуальное окружение не найдено. Запускаю setup..."
    chmod +x setup.sh
    ./setup.sh
fi

# Activate virtual environment
source venv/bin/activate

# Run Streamlit
echo "🚀 Starting Polymarket Positions Scraper..."
echo "📊 The app will open in your browser at http://localhost:8501"
echo "💡 Если браузер не откроется автоматически, откройте http://localhost:8501 вручную"
echo ""

streamlit run app.py --server.headless=false
