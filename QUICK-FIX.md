# Быстрое исправление

## Ошибка: Permission denied

## Решение:

### Шаг 1: Дайте права на выполнение

```bash
cd /home/andrey/projects/polymarket-scraper
chmod +x fix-and-run.sh run-now.sh quick-start.sh
```

### Шаг 2: Запустите скрипт

```bash
./fix-and-run.sh
```

Или используйте простой скрипт:

```bash
./run-now.sh
```

### Или выполните команды вручную:

```bash
cd /home/andrey/projects/polymarket-scraper

# Удалите старый venv
rm -rf venv

# Создайте новый
python3 -m venv venv

# Активируйте
source venv/bin/activate

# Установите
python -m pip install --upgrade pip
python -m pip install streamlit playwright pandas openpyxl
python -m playwright install chromium

# Запустите
python -m streamlit run app.py
```

## После запуска:

Приложение откроется на **http://localhost:8501**


