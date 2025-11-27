# Решение ошибки Connection Failed

## Проблема
Ошибка `ERR_EMPTY_RESPONSE` означает, что Streamlit сервер не запущен.

## Решение

### Шаг 1: Откройте терминал
Откройте терминал в вашей системе.

### Шаг 2: Перейдите в папку проекта
```bash
cd /home/andrey/projects/polymarket-scraper
```

### Шаг 3: Установите зависимости (если еще не установлены)
```bash
pip3 install streamlit playwright pandas openpyxl
```

### Шаг 4: Установите браузер Playwright
```bash
playwright install chromium
```

### Шаг 5: Запустите приложение
```bash
streamlit run app.py
```

## Альтернативный способ (через скрипт)

```bash
cd /home/andrey/projects/polymarket-scraper
chmod +x launch.sh
./launch.sh
```

## Что должно произойти:

1. В терминале появятся сообщения о запуске
2. Откроется браузер с адресом `http://localhost:8501`
3. Если браузер не откроется автоматически, откройте вручную: `http://localhost:8501`

## Проверка что сервер запущен:

В терминале должно быть видно:
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

## Если порт 8501 занят:

Используйте другой порт:
```bash
streamlit run app.py --server.port 8502
```

Затем откройте: `http://localhost:8502`

## Остановка сервера:

Нажмите `Ctrl+C` в терминале где запущен сервер.

## Важно:

- **Не закрывайте терминал** пока используете приложение
- Сервер должен быть запущен для работы приложения
- Если видите ошибку подключения - проверьте что сервер запущен в терминале


