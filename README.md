# SmartSpend AI — Windows College Project

A local-first expense tracker with a responsive Next.js UI, FastAPI backend, SQLite database, synthetic data generator, and six safe local AI-agent workflows.

## Run on Windows (no Docker / Linux / WSL)
Requirements: Python 3.11+ and Node.js 20+.

1. Extract this ZIP.
2. Double-click `setup_windows.bat`.
3. Double-click `start_smartspend.bat`.
4. Open http://localhost:3000
5. API docs: http://127.0.0.1:8000/docs

To load demo data, use Swagger and call `POST /api/demo/seed`, or run:
`backend\.venv\Scripts\python.exe -m app.seed`

## Included features
- Dashboard totals from SQLite
- Add/list/delete transactions
- Budget creation and threshold notifications
- Savings goals
- Search transactions
- AI assistant with six local agent workflows and verified database calculations
- Category suggestions
- Analytics endpoints and CSV export
- 10,000-row synthetic dataset generator
- Baseline ML training script
- PWA manifest and service worker

## Honest scope
This is a runnable college-project foundation. The AI agents use deterministic local tools by default; connecting an LLM, advanced receipt OCR, full user authentication, bank integrations, and production deployment are future enhancements. Do not use real bank credentials or sensitive financial records.
