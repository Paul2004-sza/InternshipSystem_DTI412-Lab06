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

Run automated tests: `python manage.py test` (7 tests).

> **Already have your own Lab 05 project?** Copy only `internships/serializers.py`,
> `views.py`, `views_apiview.py`, `urls.py`, the `REST_FRAMEWORK` block in `settings.py`,
> and the lines in `config/urls.py`, then `pip install djangorestframework`.

## 2. API reference

| Method | URL | Purpose | Success |
|--------|-----|---------|---------|
| GET    | `/api/v1/internships/`        | List all requests        | `200 OK` |
| POST   | `/api/v1/internships/`        | Create request           | `201 Created` |
| GET    | `/api/v1/internships/<id>/`   | Retrieve one             | `200 OK` |
| PUT    | `/api/v1/internships/<id>/`   | Full update              | `200 OK` |
| PATCH  | `/api/v1/internships/<id>/`   | Partial update           | `200 OK` |
| DELETE | `/api/v1/internships/<id>/`   | Delete                   | `204 No Content` |
| GET/POST | `/api/v1/apiview/internships/` | Part 3 demo (APIView version) | `200` / `201` |

Errors: `400` invalid body, `404` unknown id, `403` not logged in.

**POST body**
```json
{
  "company_name": "Tech Corp",
  "position": "Backend Intern",
  "start_date": "2026-06-01",
  "end_date": "2026-08-31"
}
```
`student` is set automatically from the logged-in user; `status` (always `PENDING` on create),
`id` and `created_at` are read-only.

## 3. Design notes (small fixes to the lab handout)

The handout code works as written for the *concepts*, but three tiny additions make it actually run:

1. **`student` is read-only in the serializer.** Otherwise `POST` with the handout payload fails with
   `"student": "This field is required"`, because the view fills it with `serializer.save(student=request.user)`.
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
  serializers.py   InternshipRequestSerializer          (Part 2)
  views_apiview.py APIView list/create                  (Part 3)
  views.py         Generic Views                        (Part 4)
  urls.py          /api/v1/... routes                   (Part 5)
  tests.py         automated API tests
  management/commands/seed_demo.py
postman/           importable collection with tests
scripts/make_commits.sh
docs/              verification log, pip freeze snapshot
```
