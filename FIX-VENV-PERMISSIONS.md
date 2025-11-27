# Исправление проблем с правами доступа к venv

## Проблема: Permission denied при удалении/создании venv

Venv был создан от root или другого пользователя.

## Решение:

### Вариант 1: Используйте fix-permissions.sh

```bash
cd /home/andrey/projects/polymarket-scraper
chmod +x fix-permissions.sh
./fix-permissions.sh
```

Затем:
```bash
./fix-and-run.sh
```

### Вариант 2: Вручную

```bash
cd /home/andrey/projects/polymarket-scraper

# 1. Меняем владельца venv на вашего пользователя
echo "109147" | sudo -S chown -R $USER:$USER venv

# 2. Удаляем старый venv
rm -rf venv

# 3. Создаем новый venv
python3 -m venv venv

# 4. Активируем
source venv/bin/activate

# 5. Устанавливаем зависимости
python -m pip install --upgrade pip
python -m pip install streamlit playwright pandas openpyxl

# 6. Устанавливаем браузер
python -m playwright install chromium

# 7. Запускаем
python -m streamlit run app.py
```

### Вариант 3: Удаление с sudo

```bash
cd /home/andrey/projects/polymarket-scraper

# Удаляем с sudo
echo "109147" | sudo -S rm -rf venv

# Создаем новый
python3 -m venv venv

# Продолжаем как в варианте 2
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install streamlit playwright pandas openpyxl
python -m playwright install chromium
python -m streamlit run app.py
```

## После исправления:

Приложение откроется на **http://localhost:8501**


