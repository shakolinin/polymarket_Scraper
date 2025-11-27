#!/bin/bash
# Скрипт для исправления проблем с venv и запуска

cd "$(dirname "$0")"

echo "🔧 Исправление и запуск Polymarket Scraper..."
echo ""

# Удаление старого venv
if [ -d "venv" ]; then
    echo "🧹 Удаление старого venv..."
    # Пробуем удалить обычным способом
    rm -rf venv 2>/dev/null
    # Если не получилось, пробуем с sudo
    if [ -d "venv" ]; then
        echo "⚠️  Проблема с правами. Удаляю с sudo..."
        echo "109147" | sudo -S rm -rf venv 2>/dev/null
    fi
    # Если все еще существует, меняем владельца и удаляем
    if [ -d "venv" ]; then
        echo "⚠️  Меняю владельца и удаляю..."
        echo "109147" | sudo -S chown -R $USER:$USER venv 2>/dev/null
        rm -rf venv
    fi
fi

# Создание нового venv
echo "📦 Создание виртуального окружения..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ Ошибка создания venv"
    exit 1
fi

# Активация
echo "🔌 Активация venv..."
source venv/bin/activate

# Проверка
if [ -z "$VIRTUAL_ENV" ]; then
    echo "❌ Venv не активирован!"
    exit 1
fi

echo "✅ Venv активирован: $VIRTUAL_ENV"
echo ""

# Установка
echo "📦 Установка зависимостей..."
python -m pip install --upgrade pip
python -m pip install streamlit playwright pandas openpyxl

echo "🌐 Установка браузера..."
python -m playwright install chromium

# Запуск
echo ""
echo "🚀 Запуск приложения..."
python -m streamlit run app.py

