# Установка через виртуальное окружение

## Проблема: externally-managed-environment

Система требует использования виртуального окружения для установки пакетов.

## Решение:

### Вариант 1: Используйте обновленный quick-start.sh

```bash
cd /home/andrey/projects/polymarket-scraper
./quick-start.sh
```

Скрипт автоматически:
1. Создаст виртуальное окружение
2. Установит все зависимости
3. Запустит приложение

### Вариант 2: Вручную

```bash
cd /home/andrey/projects/polymarket-scraper

# 1. Установите python3-venv (если нужно)
echo "109147" | sudo -S apt-get install -y python3-venv python3-full

# 2. Создайте виртуальное окружение
python3 -m venv venv

# 3. Активируйте его
source venv/bin/activate

# 4. Установите зависимости
pip install streamlit playwright pandas openpyxl

# 5. Установите браузер Playwright
playwright install chromium

# 6. Запустите приложение
streamlit run app.py
```

### Вариант 3: Используйте setup.sh

```bash
cd /home/andrey/projects/polymarket-scraper
chmod +x setup.sh
./setup.sh
```

Затем:
```bash
source venv/bin/activate
streamlit run app.py
```

## После установки:

Приложение откроется на **http://localhost:8501**

## Важно:

- Всегда активируйте venv перед запуском: `source venv/bin/activate`
- Или используйте `./run.sh` который делает это автоматически


