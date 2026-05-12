Sameeha Shahid (BSCS23157)

# StudySync - Minimal Optimistic Locking Demo

This is a small FastAPI app for the PDC assignment. The implemented fix demonstrates optimistic locking for shared document updates and a middleware that adds `X-Student-ID: BSCS23157` to every response.

## Run
Install dependencies and start the server (Windows: use the `py` launcher to pick the CPython install where you installed dependencies):

```powershell
py -3 -m pip install -r requirements.txt
py -3 -m uvicorn backend.main:app --reload --port 8000
```

## Demo (manual)
Run the demo using two terminals: Terminal A runs the server; Terminal B sends API requests.

### Terminal A (start server)
```powershell
py -3 -m uvicorn backend.main:app --reload --port 8000
```

### Terminal B (PowerShell - demo requests)
```powershell
# 1) Check health & header
curl.exe -i http://localhost:8000/health

# 2) Create a user
$user = Invoke-RestMethod -Uri http://localhost:8000/api/users/ -Method POST -ContentType 'application/json' -Body '{"clerk_id":"demo-user-1","email":"demo1@example.com"}'

# 3) Create a document owned by the user
$doc = Invoke-RestMethod -Uri "http://localhost:8000/api/documents/?owner_id=$($user.id)" -Method POST -ContentType 'application/json' -Body '{"title":"Shared Doc","content":"Original content"}'

# 4) Read the document and capture its version
$doc2 = Invoke-RestMethod -Uri "http://localhost:8000/api/documents/$($doc.id)" -Method GET
$ver = $doc2.version

# 5) Successful update (same version)
Invoke-RestMethod -Uri "http://localhost:8000/api/documents/$($doc.id)" -Method PUT -ContentType 'application/json' -Body ("{`"content`":`"User 1 edit`",`"version`":$ver}")

# 6) Stale update (re-using old version) — should return 409 Conflict
Invoke-RestMethod -Uri "http://localhost:8000/api/documents/$($doc.id)" -Method PUT -ContentType 'application/json' -Body ("{`"content`":`"User 2 edit`",`"version`":$ver}")
```

The last request should return `409 Conflict`, demonstrating the optimistic-locking protection.

## What It Does
- Creates users and shared documents.
- Prevents lost updates by checking a document `version` before saving.
- Adds `X-Student-ID: BSCS23157` to every response.

## Demo Flow (summary)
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

