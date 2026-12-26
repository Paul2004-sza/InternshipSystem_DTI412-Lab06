## Lab 07: ModelViewSet and Routers

This section replaces the Lab 06 API URLs above.

### Run

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver
```

### Endpoints (base: http://127.0.0.1:8000/api/v1/)

| Method | URL | Action |
|---|---|---|
| GET, POST | students/ and requests/ | List, create |
| GET, PUT, PATCH, DELETE | students/{id}/ and requests/{id}/ | Retrieve, update, delete |
| POST | requests/{id}/approve/ | Approve (supervisor or admin) |
| POST | requests/{id}/reject/ | Reject (supervisor or admin) |

### Testing

- Tests: `.\.venv\Scripts\python.exe manage.py test`
- Postman: `postman/DTI412-Lab07.postman_collection.json`
- Login: the demo `admin` account created by `seed_demo`

### Notes

- Students create requests under their own profile. Admins and supervisors send `student`.
- The migration keeps old requests and gives their owners placeholder profiles (`TEMP-<user id>`).
# Smart Internship Management System — Lab 06 (DRF REST API)

**DTI412 Special Topic in Application Development**
Lab 06: RESTful API Development with Django REST Framework

Extends the Lab 05 system with a JSON REST API for `InternshipRequest`, built first with
`APIView` (Part 3) and then refactored to **Generic Views** (Part 4).

---

## 1. Quick start

```bash
# 1) create + activate virtual environment
python -m venv venv
venv\Scripts\activate            # Windows
source venv/bin/activate         # macOS / Linux

# 2) install dependencies
python -m pip install -r requirements.txt

# 3) create database + demo users
python manage.py migrate
python manage.py seed_demo       # student1 / admin   (password: Passw0rd!123)

# 4) run
python manage.py runserver
```

Open the **Browsable API**: <http://127.0.0.1:8000/api/v1/internships/>
(log in with the **Log in** link at top-right, user `student1`).

Run automated tests: `python manage.py test` (30 tests).

> **Already have your own Lab 05 project?** Copy only `internships/serializers.py`,
> `views.py`, `views_apiview.py`, `urls.py`, the `REST_FRAMEWORK` block in `settings.py`,
> and the lines in `config/urls.py`, then `pip install djangorestframework`.

## 2. API reference

| Method | URL | Purpose | Success |
|--------|-----|---------|---------|
| GET    | `/api/v1/internships/`        | List all requests (`?status=` filter, see section 7) | `200 OK` |
| POST   | `/api/v1/internships/`        | Create request           | `201 Created` |
| GET    | `/api/v1/internships/<id>/`   | Retrieve one             | `200 OK` |
| PUT    | `/api/v1/internships/<id>/`   | Full update              | `200 OK` |
| PATCH  | `/api/v1/internships/<id>/`   | Partial update           | `200 OK` |
| DELETE | `/api/v1/internships/<id>/`   | Delete                   | `204 No Content` |
| GET/POST | `/api/v1/apiview/internships/` | Part 3 demo (APIView version) | `200` / `201` |

Errors: `400` invalid body or query, `404` unknown id, `403` not logged in (full format in section 7.4).

**POST body**
```json
{
  "company_name": "Tech Corp",
  "position": "Backend Intern",
  "start_date": "2026-06-01",
  "end_date": "2026-08-31"
}
```
`student` is set automatically from the logged-in user and returned as a nested object (Challenge A); `status` (always `PENDING` on create),
`id` and `created_at` are read-only.

## 3. Design notes (small fixes to the lab handout)

The handout code works as written for the *concepts*, but three tiny additions make it actually run:

1. **`student` is read-only in the serializer.** Otherwise `POST` with the handout payload fails with
   `"student": "This field is required"`, because the view fills it with `serializer.save(student=request.user)`
   (with Challenge A it is a read-only nested object).
2. **Authentication is required** (`IsAuthenticated`) — `request.user` would be `AnonymousUser`
   and crash on save. `BasicAuthentication` is enabled for Postman; `SessionAuthentication` for the Browsable API.
3. **`LOGIN_REDIRECT_URL`** points to the API; Django's default (`/accounts/profile/`) is a 404 after login.

## 4. Postman

1. Import `postman/DTI412-Lab06.postman_collection.json`.
2. Start the server, make sure `seed_demo` was run. Auth (Basic) and variables are pre-configured.
3. Run requests **1 → 5** in order. Each has built-in tests (green ✔ in *Test Results*), and
   request 2 stores the new id in `{{internship_id}}` for requests 3–5.

## 5. Submission checklist (Section 8)

- [ ] **GitHub repo URL** — run `bash scripts/make_commits.sh`, then push (see below).
- [ ] **Screenshot #1** — Browser, `http://127.0.0.1:8000/api/v1/internships/` logged in (shows the DRF page with *GET/POST* form).
- [ ] **Screenshot #2** — Postman **GET** `/api/v1/internships/` → `200 OK` + JSON body.
- [ ] **Screenshot #3** — Postman **POST** `/api/v1/internships/` → `201 Created`.
- [ ] **Screenshot #4** — Postman **DELETE** `/api/v1/internships/1/` → `204 No Content`.

Tips: show the full URL, method, **status badge** and response body. For #4, the item must exist — run the POST first;
if the new id is not `1`, use that id in the URL (the collection does this automatically via `{{internship_id}}`).

```bash
git remote add origin https://github.com/<you>/internship-system.git
git branch -M main
git push -u origin main
```

`docs/verification_log.txt` contains real `curl` output of the whole flow (200/201/200/200/204/404/400)
produced against this code, for comparison with your own results.

## 6. Project layout

```
config/            settings.py (DRF + auth config), urls.py
accounts/          custom User (role)
internships/
  models.py        InternshipRequest
  serializers.py   Serializers, nested student, validate (Part 2, Challenges A, C)
  exceptions.py    JSON error envelope handler
  views_apiview.py APIView list/create                  (Part 3)
  views.py         Generic Views + status filter        (Part 4, Challenge B)
  urls.py          /api/v1/... routes                   (Part 5)
  tests.py         automated API tests
  management/commands/seed_demo.py
postman/           importable collection with tests
scripts/make_commits.sh
docs/              verification log, pip freeze snapshot
```

---

## 7. Advanced challenges (Section 9)

### 7.1 Challenge A - nested student output
`internships/serializers.py` adds a read-only `StudentSerializer` (`username`, `email`, `role`) and nests it in
`InternshipRequestSerializer` instead of the raw student ID:

```json
{
  "id": 1,
  "student": {"username": "student1", "email": "student1@example.com", "role": "STUDENT"},
  "company_name": "Tech Corp",
  "position": "Backend Intern",
  "start_date": "2026-06-01",
  "end_date": "2026-08-31",
  "status": "PENDING",
  "created_at": "2026-12-14T13:23:46.386874+07:00"
}
```
The queryset uses `select_related("student")`, so listing N requests costs a constant number of SQL queries (no N+1).

### 7.2 Challenge B - filter by status
`get_queryset()` in `InternshipRequestListCreateView` reads `?status=`:

| Request | Result |
|---------|--------|
| `/api/v1/internships/?status=APPROVED` | only approved requests |
| `/api/v1/internships/?status=approved` | same (case-insensitive, spaces trimmed) |
| `/api/v1/internships/?status=` | ignored, returns everything |
| `/api/v1/internships/?status=banana` | `400` with the list of allowed values |

Try it with data: `python manage.py seed_demo --with-samples` (creates one PENDING, one APPROVED, one REJECTED request).

### 7.3 Challenge C - date validation
`validate()` in `InternshipRequestSerializer` requires `start_date < end_date` (equal dates are rejected).
It works for POST, PUT **and PATCH**: when only one date is sent, the other is read from the stored object.
The error is attached to the field that was sent (`end_date`, or `start_date` for a PATCH of only the start).

### 7.4 Error handling
`internships/exceptions.py` is registered as DRF's `EXCEPTION_HANDLER`, so **every** error has the same shape:

```json
{
  "error": {
    "status_code": 400,
    "code": "validation_error",
    "message": "Invalid input. Please correct the highlighted fields.",
    "details": {"end_date": ["start_date must be strictly earlier than end_date."]}
  }
}
```

| Status | `code` | When |
|--------|--------|------|
| 400 | `validation_error` / `bad_request` | invalid fields, bad `?status=`, malformed JSON |
| 401 / 403 | `not_authenticated` / `permission_denied` | not logged in |
| 404 | `not_found` | unknown id |
| 405 | `method_not_allowed` | e.g. `DELETE` on the list URL |
| 409 | `conflict` | database `IntegrityError` (logged, transaction rolled back) |
| 500 | `server_error` | unexpected bug: traceback is **logged**, client gets a safe generic message |

`details` appears only for validation errors.

### 7.5 Tests and Postman
- `python manage.py test` runs 30 tests (CRUD, A, B, C, error envelope, 409/500 handling, query count).
- Postman collection has two folders: **1. Lab 06 core** and **2. Advanced Challenges** (each request has tests).
- `docs/verification_log_advanced.txt` holds real `curl` output for every challenge.

### 7.6 Commit the challenges (after the 9 lab commits)
```bash
git add internships/serializers.py
git commit -m "Challenge A and C: nested student output and start/end date validation"
git add internships/models.py internships/views.py
git commit -m "Challenge B: filter internship requests by status query parameter"
git add internships/exceptions.py config/settings.py
git commit -m "Add consistent JSON error handling and logging"
git add internships/tests.py internships/management postman
git commit -m "Add tests, sample data and Postman requests for advanced challenges"
git add README.md docs
git commit -m "Document advanced challenges"
git push
```
