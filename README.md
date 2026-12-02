# Retail Analytics Pipeline

Backend-oriented Data Engineering проект на Python для обработки розничных данных и построения аналитического pipeline.

## О проекте

Проект представляет собой Python-приложение, реализующее ETL-процесс: получение данных из CSV, валидацию, трансформацию и загрузку в PostgreSQL. Оркестрация процесса выполняется через Apache Airflow.

Основной акцент сделан на организации backend-кода, взаимодействии с реляционной базой данных, надёжности загрузки данных и контейнеризации инфраструктуры.

## Технологический стек

- Python 3.12 — основная backend-логика
- PostgreSQL 16 — хранение и обработка данных
- SQLAlchemy 2.0 — взаимодействие с базой данных
- pandas — обработка данных
- Docker / Docker Compose — контейнеризация и управление инфраструктурой
- pytest — модульное тестирование
- Apache Airflow 3.1 — оркестрация ETL-процессов
- Git / GitHub — контроль версий и управление исходным кодом

## Архитектура

Проект разделён на отдельные модули:

- `ingestion` — получение данных из CSV
- `validation` — проверка качества и целостности данных
- `transformation` — подготовка и преобразование данных
- `database` — подключение к PostgreSQL и загрузка данных

Загрузка выполняется с использованием транзакций и механизма UPSERT, обеспечивающего повторную обработку одного и того же набора данных без дублирования записей.

## База данных

PostgreSQL содержит четыре связанные таблицы:

- `stores` — магазины
- `products` — товары
- `sales` — продажи
- `sale_items` — позиции продаж

Используются первичные и внешние ключи, ограничения целостности, уникальные ограничения и индексы.

## SQL Analytics

Реализованы аналитические запросы для расчёта выручки, среднего чека, эффективности магазинов, категорий товаров и динамики продаж.

Все 6 SQL-запросов находятся в `sql/marts/` и успешно выполнялись через PostgreSQL.

## Оркестрация через Apache Airflow

ETL-процесс автоматизирован через DAG `retail_etl`, который запускает существующий скрипт `scripts/run_etl.py` по расписанию `@daily`.

Airflow развёрнут в отдельном контейнере через `docker-compose.yml` и использует локальный Docker-образ на базе `apache/airflow:3.1.5-python3.12` с установленными зависимостями.

DAG настроен со следующими параметрами:

- `schedule="@daily"`
- `catchup=False`
- `max_active_runs=1`
- один retry при ошибке с задержкой 5 минут

Доступ к Airflow UI: `http://localhost:8080`. Логин `admin`, пароль создаётся автоматически при первом запуске и может быть получен командой:

```bash
docker exec retail_airflow cat /opt/airflow/standalone_admin_password.txt
```

## Запуск проекта

```bash
pip install -r requirements.txt
cp .env.example .env
docker compose up -d
python scripts/generate_data.py
python scripts/run_etl.py
pytest -v
```

Перед запуском необходимо настроить `.env` и применить SQL-схему из `sql/ddl/`.

Для запуска Airflow вместе с базой:

```bash
docker compose up -d --build
```

После запуска DAG `retail_etl` доступен в веб-интерфейсе Airflow и запускается вручную или по расписанию.

## Тестовые данные

- 5 магазинов
- 30 товаров
- 500 продаж
- 1529 позиций продаж

Все 4 unit-теста и 6 аналитических SQL-запросов успешно прошли проверку. DAG `retail_etl` успешно выполняет полный ETL-процесс и загружает данные в PostgreSQL.

## Структура проекта

```text
retail-analytics-pipeline/
├── airflow/
│   ├── Dockerfile
│   └── dags/
│       └── retail_etl_dag.py
├── data/
│   └── raw/
├── scripts/
│   ├── generate_data.py
│   └── run_etl.py
├── sql/
│   ├── ddl/
│   └── marts/
├── src/
│   └── retail_pipeline/
│       ├── ingestion/
│       ├── validation/
│       ├── database/
│       ├── config.py
│       └── transformation.py
├── tests/
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
└── .env.example
```

## Дальнейшее развитие

- Расширение автоматизированного тестирования
- Инкрементальная загрузка данных
- Логирование и мониторинг pipeline
- CI через GitHub Actions
