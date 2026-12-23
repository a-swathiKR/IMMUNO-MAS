# Product Understanding → MA-01 / RA-01 integration

## What changed
- `POST /products/confirm` validates and stores a confirmed product profile in `Backend/data/product_proposals.json`.
- `GET /products` returns saved proposals.
- The confirmation endpoint passes the profile to the existing PortfolioManager, which routes the work through MA-01 / RA-01 (or their active backups when resilience state requires it).
- MA-01 returns profile-derived research directions. RA-01 returns profile-derived potential risk areas.
- The frontend now calls the confirmation endpoint and displays the saved proposal ID and both agent reports.

## Important limitation
This is an integration prototype, not real market research. MA-01 and RA-01 currently produce qualitative, profile-based preliminary outputs. They do not query verified market, competitor, financial, regulatory, or security datasets. The API deliberately labels the result `PRELIMINARY_ASSESSMENT_ONLY` and does not issue a deployment/investment recommendation.

## Run
From the project root, use two terminals.

Backend:
```powershell
cd Backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install fastapi uvicorn pydantic
uvicorn main:app --reload
```

Frontend:
```powershell
cd Frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## API smoke test
After starting the backend, open `http://127.0.0.1:8000/docs` and test:
- `POST /products/understand`
- `POST /products/confirm`
- `GET /products`

The confirmation endpoint stores records locally in a JSON file. This is suitable for the current prototype only; a database and authentication/authorization should be added before multi-user or production use.
