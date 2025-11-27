#!/bin/bash
# Простой скрипт запуска

cd /home/andrey/projects/polymarket-scraper

# Удаление старого venv
rm -rf venv

# Создание нового venv
python3 -m venv venv

# Активация
source venv/bin/activate

# Установка
python -m pip install --upgrade pip
python -m pip install streamlit playwright pandas openpyxl
python -m playwright install chromium

# Запуск
python -m streamlit run app.py


