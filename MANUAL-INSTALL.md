# Ручная установка (если скрипт не работает)

Если скрипт все еще выдает ошибку externally-managed-environment, выполните команды вручную:

## Шаг 1: Установите python3-venv

```bash
echo "109147" | sudo -S apt-get update
echo "109147" | sudo -S apt-get install -y python3-venv python3-full
```

## Шаг 2: Создайте виртуальное окружение

```bash
cd /home/andrey/projects/polymarket-scraper
python3 -m venv venv
```

## Шаг 3: Активируйте venv

```bash
source venv/bin/activate
```

**Важно:** После активации в начале строки терминала должно появиться `(venv)`

## Шаг 4: Обновите pip

```bash
pip install --upgrade pip
```

## Шаг 5: Установите зависимости

```bash
pip install streamlit playwright pandas openpyxl
```

## Шаг 6: Установите браузер Playwright

```bash
playwright install chromium
```

## Шаг 7: Запустите приложение

```bash
streamlit run app.py
```

## Проверка что venv активирован:

Выполните:
```bash
which python
which pip
```

Оба должны показывать пути в `venv/bin/`, например:
- `/home/andrey/projects/polymarket-scraper/venv/bin/python`
- `/home/andrey/projects/polymarket-scraper/venv/bin/pip`

## Если venv не активируется:

Попробуйте:
```bash
cd /home/andrey/projects/polymarket-scraper
. venv/bin/activate
```

(точка в начале = source)


