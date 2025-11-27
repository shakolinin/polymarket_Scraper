#!/bin/bash
# Быстрый запуск с установкой всех зависимостей

cd "$(dirname "$0")"

echo "🔧 Установка и запуск Polymarket Scraper..."
echo ""

# Проверка python3-venv
if ! python3 -m venv --help >/dev/null 2>&1; then
    echo "📦 Установка python3-venv..."
    echo "109147" | sudo -S apt-get update -qq 2>/dev/null
    echo "109147" | sudo -S apt-get install -y python3-venv python3-full 2>/dev/null
fi

# Удаление старого venv если есть проблемы
if [ -d "venv" ]; then
    echo "🧹 Очистка старого venv..."
    rm -rf venv
fi

# Создание виртуального окружения
echo "📦 Создание виртуального окружения..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "❌ Ошибка создания venv. Проверьте права доступа."
    exit 1
fi

# Активация виртуального окружения
echo "🔌 Активация виртуального окружения..."
source venv/bin/activate

# Проверка что venv активирован
if [ -z "$VIRTUAL_ENV" ]; then
    echo "❌ Ошибка активации venv"
    echo "Попробуйте вручную: source venv/bin/activate"
    exit 1
fi

echo "✅ Виртуальное окружение активировано: $VIRTUAL_ENV"
echo "Python: $(which python)"
echo "Pip: $(which pip)"
echo ""

# Обновление pip
echo "📦 Обновление pip..."
python -m pip install --upgrade pip >/dev/null 2>&1

# Установка зависимостей
echo "📦 Установка зависимостей..."
python -m pip install streamlit playwright pandas openpyxl

if [ $? -ne 0 ]; then
    echo "❌ Ошибка установки зависимостей"
    exit 1
fi

# Установка браузера
echo "🌐 Установка браузера Playwright..."
python -m playwright install chromium 2>&1 | tail -2

# Проверка установки
echo ""
echo "✅ Проверка установки..."
if python -c "import streamlit" 2>/dev/null; then
    echo "✅ Streamlit установлен"
else
    echo "❌ Streamlit не установлен"
    exit 1
fi

if python -c "from playwright.sync_api import sync_playwright" 2>/dev/null; then
    echo "✅ Playwright установлен"
else
    echo "❌ Playwright не установлен"
    exit 1
fi

# Запуск
echo ""
echo "🚀 Запуск приложения..."
echo "📊 Приложение откроется на http://localhost:8501"
echo ""

# Используем python -m streamlit вместо streamlit напрямую
python -m streamlit run app.py --server.headless=false
