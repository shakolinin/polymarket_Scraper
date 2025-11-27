#!/bin/bash
# Скрипт запуска Streamlit приложения

cd "$(dirname "$0")"

echo "🔍 Проверка зависимостей..."

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "❌ python3 не найден"
    exit 1
fi

# Проверка streamlit
if ! python3 -c "import streamlit" 2>/dev/null; then
    echo "📦 Установка streamlit..."
    pip3 install streamlit
fi

# Проверка playwright
if ! python3 -c "from playwright.sync_api import sync_playwright" 2>/dev/null; then
    echo "📦 Установка playwright..."
    pip3 install playwright
    python3 -m playwright install chromium
fi

# Проверка других зависимостей
if ! python3 -c "import pandas, openpyxl" 2>/dev/null; then
    echo "📦 Установка pandas и openpyxl..."
    pip3 install pandas openpyxl
fi

echo "✅ Зависимости проверены"
echo ""
echo "🚀 Запуск Streamlit приложения..."
echo "📊 Приложение откроется в браузере на http://localhost:8501"
echo ""

# Запуск Streamlit
streamlit run app.py --server.headless=false


