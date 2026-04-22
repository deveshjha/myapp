# Bhumi AI Core (MVP Prototype)

This is a working backend prototype for the Bhumi AI companion module.

## What is implemented
- FastAPI service with core endpoints:
  - `GET /health`
  - `POST /v1/conversation/turn`
  - `POST /v1/memory/upsert`
  - `GET /v1/briefing/daily?user_id=...`
  - `POST /v1/sos/escalate`
- Role/tone adaptation (`senior`, `youth`, `professional`, `rural`, `auto`)
- Basic safety detection for crisis keywords
- In-memory user memory/event/sos stores
- Tests with `pytest`

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open API docs:
- http://127.0.0.1:8000/docs

## Run tests
```bash
pytest -q
```
