#!/bin/bash
# Исправление прав доступа к venv

cd /home/andrey/projects/polymarket-scraper

echo "🔧 Исправление прав доступа..."

# Меняем владельца venv на текущего пользователя
if [ -d "venv" ]; then
    echo "📝 Меняю владельца venv..."
    echo "109147" | sudo -S chown -R $USER:$USER venv 2>/dev/null
    
    # Теперь удаляем
    echo "🧹 Удаляю старый venv..."
    rm -rf venv
fi

# Создаем новый venv
echo "📦 Создаю новый venv..."
python3 -m venv venv

if [ $? -eq 0 ]; then
    echo "✅ Venv создан успешно!"
else
    echo "❌ Ошибка создания venv"
    exit 1
fi

echo "✅ Готово! Теперь запустите: ./fix-and-run.sh"


