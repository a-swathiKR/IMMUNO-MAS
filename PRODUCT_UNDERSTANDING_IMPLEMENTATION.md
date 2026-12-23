# Product Understanding Module – First Prototype

## What was added

- `Backend/agents/product_understanding.py`: transparent keyword/rule-based product profiling.
- `POST /products/understand`: validates a product proposal and returns a draft profile, suggested market research directions, and risk assessment directions.
- `Frontend/src/pages/ProductUnderstanding.tsx`: product proposal form, profile preview, and explicit user confirmation control.
- Sidebar and header navigation entry for Product Understanding.
- Typed frontend API request/response helpers in `Frontend/src/services/api.ts`.

## Important scope limitation

This is a first-stage rule-based prototype, not an LLM implementation. The confidence value is a rule-coverage indicator, not calibrated model confidence. The endpoint does not fetch external market data, run MA-01/RA-01, persist proposals, or generate a corporate decision report. The confirmation control currently confirms in browser-session state only.

## Run

Backend (from `Backend/`):

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Frontend (from `Frontend/`):

```bash
npm install
npm run dev
```

Open the Product Understanding page from the sidebar. The frontend expects the backend at `http://127.0.0.1:8000` unless `VITE_API_BASE_URL` is configured.

## Verification performed

- Python bytecode compilation passed for `Backend/main.py` and `Backend/agents/product_understanding.py`.
- Direct function smoke test passed for a sample AI enterprise automation proposal.
- Frontend production build was not run because `node_modules` was not present in the uploaded project environment.
