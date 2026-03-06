# Task Service API

CRUD сервіс для управління завданнями на FastAPI.

## Запуск

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Docker

```bash
docker-compose up --build
```

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/tasks` | Список завдань |
| POST | `/tasks` | Створити завдання |
| GET | `/tasks/{id}` | Отримати завдання |
| PUT | `/tasks/{id}` | Оновити завдання |
| DELETE | `/tasks/{id}` | Видалити завдання |
| GET | `/health` | Health check |

Документація: http://localhost:8000/docs

## Тести

```bash
pytest -v
```
