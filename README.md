Sameeha Shahid (BSCS23157)

# StudySync - Minimal Optimistic Locking Demo

This project is a small FastAPI app for the PDC assignment. The only code fix implemented here is optimistic locking for shared document updates.

## Run
This starts the FastAPI server so the API endpoints are available for the demo.
```bash
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload --port 8000
```

## Test
This runs the automated test that checks the header and the optimistic-locking fix.
```bash
python -m pytest tests/test_problems.py -v
```

## Demo
This is the exact manual demo flow: start the server in one terminal and send requests from a second terminal.
Use two terminals. Terminal A runs the server. Terminal B sends the API requests.

### Terminal A
This starts the server and keeps it running while you demo the API.
```bash
python -m uvicorn backend.main:app --reload --port 8000
```

### Terminal B
These commands show the header, create a user and document, then prove the stale update is blocked.
```bash
curl.exe -i http://localhost:8000/health

$user = Invoke-RestMethod -Uri http://localhost:8000/api/users/ -Method POST -ContentType 'application/json' -Body '{"clerk_id":"demo-user-1","email":"demo1@example.com"}'

$doc = Invoke-RestMethod -Uri "http://localhost:8000/api/documents/?owner_id=$($user.id)" -Method POST -ContentType 'application/json' -Body '{"title":"Shared Doc","content":"Original content"}'

$doc2 = Invoke-RestMethod -Uri "http://localhost:8000/api/documents/$($doc.id)" -Method GET

$ver = $doc2.version

Invoke-RestMethod -Uri "http://localhost:8000/api/documents/$($doc.id)" -Method PUT -ContentType 'application/json' -Body ("{`"content`":`"User 1 edit`",`"version`":$ver}")

Invoke-RestMethod -Uri "http://localhost:8000/api/documents/$($doc.id)" -Method PUT -ContentType 'application/json' -Body ("{`"content`":`"User 2 edit`",`"version`":$ver}")
```

The last command should return `409 Conflict`, which is the proof that the optimistic-locking fix works.

## What It Does
- Creates users and shared documents.
- Prevents lost updates by checking a document version before saving.
- Adds `X-Student-ID: BSCS23157` to every response.

## Demo Flow
1. Start the server in Terminal A.
2. Check `GET /health` and show `X-Student-ID: BSCS23157`.
3. Create a user and a document.
4. Update the document once successfully.
5. Retry the update with the old version and show `409 Conflict`.
6. Explain that the conflict proves the lost-update fix is working.

## Main Endpoints
- `GET /health`
- `GET /`
- `POST /api/users/`
- `GET /api/users/{user_id}`
- `POST /api/documents/`
- `GET /api/documents/{doc_id}`
- `PUT /api/documents/{doc_id}`

