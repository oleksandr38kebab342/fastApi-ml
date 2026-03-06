# Users API Integration

Сервіс для отримання користувачів із зовнішнього API та збереження у CSV. Використовує FastAPI, Celery, Redis.

## Запуск

```bash
docker-compose up --build
```

API доступний на `http://localhost:8000`.

## API Endpoints

| Метод | Шлях | Опис |
|-------|------|------|
| GET | `/` | Інформація про API |
| GET | `/health` | Перевірка стану |
| POST | `/fetch-users` | Запуск задачі отримання користувачів |
| GET | `/task/{task_id}` | Статус задачі |
| GET | `/download-csv` | Завантажити CSV |

## Приклади

```bash
curl -X POST http://localhost:8000/fetch-users
curl http://localhost:8000/task/{task_id}
curl -O http://localhost:8000/download-csv
```

## Автоматичний запуск

Celery Beat запускає задачу `fetch_and_save_users` кожну годину. Налаштування в `app/celery_app.py`.

## Керування

```bash
docker-compose logs -f
docker-compose down
```
