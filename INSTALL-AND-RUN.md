# Установка и запуск

## Проблема: pip3 не найден

## Решение:

Выполните эти команды в терминале по порядку:

### 1. Установите pip3 (если не установлен):
```bash
echo "109147" | sudo -S apt-get update
echo "109147" | sudo -S apt-get install -y python3-pip
```

### 2. Установите зависимости:
```bash
cd /home/andrey/projects/polymarket-scraper
python3 -m pip install --user streamlit playwright pandas openpyxl
```

### 3. Установите браузер Playwright:
```bash
python3 -m playwright install chromium
```

### 4. Запустите приложение:
```bash
./run.sh
```

Или вручную:
```bash
streamlit run app.py
```

## Альтернатива (если pip3 все еще не работает):

Используйте `python3 -m pip` вместо `pip3`:

```bash
cd /home/andrey/projects/polymarket-scraper

# Установка через python3 -m pip
python3 -m pip install --user streamlit
python3 -m pip install --user playwright
python3 -m pip install --user pandas openpyxl

# Установка браузера
python3 -m playwright install chromium

# Запуск
streamlit run app.py
```

## После запуска:

Приложение откроется на http://localhost:8501

Если не откроется автоматически, откройте этот адрес в браузере вручную.


