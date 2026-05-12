Sameeha Shahid (BSCS23157)

# StudySync - Minimal Optimistic Locking Demo

This project is a small FastAPI app for the PDC assignment. The only code fix implemented here is optimistic locking for shared document updates.

## Run
```bash
pip install -r requirements.txt
cd backend
python main.py
```

## Test
```bash
cd tests
pytest test_problems.py -v
```

## What It Does
- Creates users and shared documents.
- Prevents lost updates by checking a document version before saving.
- Adds `X-Student-ID: BSCS23157` to every response.

## Main Endpoints
- `GET /health`
- `GET /`
- `POST /api/users/`
- `GET /api/users/{user_id}`
- `POST /api/documents/`
- `GET /api/documents/{doc_id}`
- `PUT /api/documents/{doc_id}`

