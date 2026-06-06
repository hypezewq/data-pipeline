# 📊 Data Pipeline — курсы валют

ETL-пайплайн: Extract (API) → Transform (нормализация) → Load (SQLite / CSV).

## Архитектура

```
extractors/currency.py   — HTTP-запрос к open.er-api.com
transformers/currency.py — обогащение: названия, обратный курс, округление
loaders/sqlite_loader.py — сохранение в SQLite с историей
loaders/csv_loader.py    — экспорт в CSV
main.py                  — CLI (Typer)
```

## Стек

- **httpx** — HTTP-клиент
- **Typer** + **Rich** — CLI с красивым выводом
- **sqlite3** — встроенный модуль Python, без зависимостей

## Установка

```bash
pip install -r requirements.txt
```

## Команды

```bash
# Получить и показать курсы (USD по умолчанию)
python main.py fetch

# Другая базовая валюта
python main.py fetch --base EUR

# Выбрать конкретные валюты
python main.py fetch --targets RUB,CNY,JPY

# Сохранить в SQLite
python main.py fetch --save

# Экспорт в CSV
python main.py fetch --csv
python main.py fetch --csv --output my_rates.csv

# История из БД (нужен предварительный fetch --save)
python main.py history USD/RUB
python main.py history EUR/GBP --limit 20

# Только экспорт в CSV
python main.py export --base USD --output rates.csv
```
