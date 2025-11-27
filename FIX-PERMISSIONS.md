# Исправление проблем с правами доступа

## Проблема: Permission denied при создании venv

## Решение:

### Вариант 1: Используйте fix-and-run.sh

```bash
cd /home/andrey/projects/polymarket-scraper
./fix-and-run.sh
```

### Вариант 2: Вручную

```bash
cd /home/andrey/projects/polymarket-scraper

# 1. Удалите старый venv (если есть проблемы)
rm -rf venv

# 2. Создайте новый venv (от вашего пользователя, не от root!)
python3 -m venv venv

# 3. Активируйте
source venv/bin/activate

# Проверьте что активирован (должно быть (venv) в начале строки)
# Или:
echo $VIRTUAL_ENV
# Должно показать путь

# 4. Установите зависимости
python -m pip install --upgrade pip
python -m pip install streamlit playwright pandas openpyxl

# 5. Установите браузер
python -m playwright install chromium

# 6. Запустите
python -m streamlit run app.py
```

## Важно:

- **Не используйте sudo** при создании venv
- **Не запускайте скрипты от root** - создавайте venv от вашего пользователя
- Используйте `python -m streamlit` вместо просто `streamlit`
- Используйте `python -m pip` вместо просто `pip` (для надежности)

## Проверка:

После активации venv выполните:
```bash
which python
# Должно быть: /home/andrey/projects/polymarket-scraper/venv/bin/python

which pip
# Должно быть: /home/andrey/projects/polymarket-scraper/venv/bin/pip
```

Если пути не в venv - venv не активирован!


