# Инструкция по запуску

## Быстрый запуск:

### Вариант 1: Используя скрипт
```bash
cd /home/andrey/projects/polymarket-scraper
chmod +x run.sh
./run.sh
```

### Вариант 2: Вручную

1. **Установите зависимости:**
```bash
cd /home/andrey/projects/polymarket-scraper
pip3 install -r requirements.txt
```

2. **Установите Playwright браузеры:**
```bash
playwright install chromium
```

3. **Запустите приложение:**
```bash
streamlit run app.py
```

## После запуска:

Приложение откроется автоматически в браузере по адресу:
- **http://localhost:8501**

Если не открылось автоматически, откройте этот адрес вручную.

## Использование:

1. В поле ввода вставьте URL профиля Polymarket с позициями, например:
   ```
   https://polymarket.com/@FirstOrder?tab=positions
   ```

2. Нажмите кнопку **"🔍 Scrape Data"**

3. Дождитесь завершения парсинга (может занять несколько секунд)

4. Просмотрите данные в таблице

5. Нажмите **"📥 Download Excel File"** для скачивания результатов

## Остановка приложения:

Нажмите `Ctrl+C` в терминале где запущено приложение.

## Устранение проблем:

### Если не установлен streamlit:
```bash
pip3 install streamlit
```

### Если не установлен playwright:
```bash
pip3 install playwright
playwright install chromium
```

### Если порт 8501 занят:
Измените порт в команде запуска:
```bash
streamlit run app.py --server.port 8502
```


