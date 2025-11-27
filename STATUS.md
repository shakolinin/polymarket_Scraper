# Статус запуска

## Скрипт quick-start.sh запущен

Скрипт выполняет:
1. ✅ Установку pip3 (если нужно)
2. ✅ Установку зависимостей (streamlit, playwright, pandas, openpyxl)
3. ✅ Установку браузера Playwright
4. ✅ Запуск Streamlit приложения

## Проверка статуса:

### В терминале выполните:
```bash
# Проверка процессов
ps aux | grep streamlit

# Проверка порта
ss -tlnp | grep :8501

# Проверка доступности
curl http://localhost:8501
```

## Если приложение запущено:

Откройте в браузере: **http://localhost:8501**

## Если приложение не запустилось:

Выполните в терминале:
```bash
cd /home/andrey/projects/polymarket-scraper
./quick-start.sh
```

Или вручную:
```bash
cd /home/andrey/projects/polymarket-scraper
python3 -m pip install --user streamlit playwright pandas openpyxl
python3 -m playwright install chromium
streamlit run app.py
```

## Логи:

Если нужно посмотреть логи запуска, проверьте вывод в терминале где запущен скрипт.


