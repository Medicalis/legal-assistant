Backend (FastAPI) for Legal Assistant


Steps to run locally:

1. Create a virtualenv: python -m venv .venv
2. Activate it and install deps: pip install -r requirements.txt
3. Copy .env.example to .env and adjust if needed
4. Start Qdrant (see docker-compose at project root) or run a local instance
5. Add some TXT or text-based PDFs into data/docs/
6. Run ingestion: python app/ingest.py
7. Start API: uvicorn app.main:app --reload --port 8000
