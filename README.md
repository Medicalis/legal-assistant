Legal Assistant - Full starter (backend + frontend + Qdrant)


How to start (quick):
1) Install Docker and Docker Compose
2) From project root run: docker compose up --build -d
3) Backend will be available at http://localhost:8000
4) Frontend dev server: cd frontend && npm install && npm run dev (or use Docker build)
5) Copy .env.example in backend/.env and adapt if needed
6) Add docs into data/docs/ and run backend ingestion: python backend/app/ingest.py
7) Test: POST http://localhost:8000/ask with JSON {"question": "Quels sont les délais de paiement de la TVA ?"}

Note: This starter is opinionated and minimal. Adjust for production security and scale.
