# Architecture and implementation notes

Browser/PWA (Next.js) -> FastAPI REST API -> SQLAlchemy -> SQLite.

Six local agent workflows:
1. Expense Agent: keyword-based category suggestions.
2. Budget Agent: reads budgets and calculates usage.
3. Analysis Agent: computes income, expense and net totals.
4. Prediction Agent: historical monthly average baseline.
5. Anomaly Agent: flags unusually large amounts for human review.
6. Report Agent: savings goal summaries.

All calculations use backend data. No arbitrary SQL is exposed to the language model. These are deterministic agent workflows; an LLM provider can be added later.
