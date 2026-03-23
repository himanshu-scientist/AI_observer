# AI Observer

AI Observer is a minimal Arize-like model observability + governance + cost monitoring platform.

## Quickstart

1. python -m venv .venv
2. .venv\Scripts\activate
3. pip install -r requirements.txt
4. uvicorn AI_observer.api:app --reload

## Endpoints

- GET /health
- POST /ingest
- GET /metrics/performance?model_id=1
- GET /metrics/drift?model_id=1
- POST /governance/event
- GET /governance/overview?model_id=1
- POST /cost/record
- GET /cost/summary?model_id=1
