# ML Priority Classifier

Класифікація пріоритету задачі (high/low) за текстовим описом. TF-IDF + Logistic Regression, FastAPI.

## Запуск

```bash
pip install -r requirements.txt
python src/train.py --data data/sample_data.csv --out model/
uvicorn src.api:app --host 0.0.0.0 --port 8000
```

## Приклад запиту

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"task_description": "Fix critical payment bug"}'
```

Відповідь: `{"prediction": "high", "probability": 0.93}`

## Ендпоінти

| Метод | URL | Опис |
|-------|-----|------|
| POST | /predict | Передбачення пріоритету |
| GET | /health | Статус сервісу |
| GET | /info | Метадані моделі |
| GET | /docs | Swagger UI |

## Тести

```bash
pytest tests/ -v
```

## Docker

```bash
docker build -t ml-priority .
docker run -p 8000:8000 ml-priority
```
