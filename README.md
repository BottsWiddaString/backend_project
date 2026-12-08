# Game Sessions Backend

A Flask API for managing users and game sessions. This service runs in Docker with PostgreSQL and uses Flask-Migrate / Alembic for database migrations.

---

## Requirements

- Docker and Docker Compose installed
- `curl` (or a REST client like Postman)
- (Optional) Python + virtualenv if you want to run tests locally

---

## Environment Setup (`.env`)

Create a `.env` file in the project root (or copy from `.env.example` if available) and configure the following variables before starting the application:

```env
JWT_SECRET=your-secret-key-here
DATABASE_URL=postgresql+psycopg://testAdmin:your_password@db:5432/appdb
JWT_LIFETIME_MINUTES=45
ENV_TEST=local
```

### Variable Reference

| Variable | Description | Requirement / Example |
| :--- | :--- | :--- |
| `JWT_SECRET` | Secret key used to sign and verify JWT tokens | Non-empty string |
| `DATABASE_URL` | PostgreSQL connection string | Valid Postgres URL (e.g., `postgresql+psycopg://user:pass@db:5432/appdb`) |
| `JWT_LIFETIME_MINUTES` | Token expiration duration in minutes | Integer `> 1` (e.g., `60`) |
| `ENV_TEST` | Environment identifier for local runs | `local` |

> **Note:** Make sure `.env` is listed in your `.gitignore` so secrets are never committed to version control.

---

## Running the App with Docker Compose

From the project root:

```bash
docker compose up
```

This will:
- Start the `db` service (PostgreSQL)
- Start the `web` service (Flask app via Gunicorn on port `8000`)
- Wait until the database is healthy before starting the web container

The API will be available at:

```text
http://127.0.0.1:8000
```

---

## Applying Database Migrations

The app uses Flask-Migrate / Alembic for schema management. After running `docker compose up` and once the `web` and `db` containers are running, apply migrations inside the web container:

```bash
docker compose exec web bash -lc 'export FLASK_APP=wsgi.py && flask db upgrade'
```

This will:
- Connect to the Postgres database at `db:5432/appdb`
- Create the required tables (including `users`)
- Apply all migration scripts under `migrations/versions`

You only need to re-run this when:
- You start with a fresh database volume
- You add new migrations

---

## Health Check

*(If you have a health endpoint, adjust this as needed)*

```bash
curl -i http://127.0.0
```

**Expected:**
- `200 OK`
- A simple JSON or text response indicating the service is healthy

> **Note:** A passing health check means the app is up, but does not guarantee that database migrations have been applied.

---

## Testing the `/register` Endpoint

### 1. Successful Registration

Send a `POST /register` request with a new username and password:

```bash
curl -i -X POST http://127.0.0 \
  -H "Content-Type: application/json" \
  -d '{"username":"DebugUser001","password":"SomePassword123"}'
```

**Expected response:**
- **Status:** `201 CREATED`
- **Body (example):**
```json
{
  "id": 1,
  "status": "registered",
  "username": "DebugUser001"
}
```

### 2. Duplicate Username

Send the same request again with the same username:

```bash
curl -i -X POST http://127.0.0 \
  -H "Content-Type: application/json" \
  -d '{"username":"DebugUser001","password":"SomePassword123"}'
```

**Expected response:**
- **Status:** `409 CONFLICT`
- **Body (example):**
```json
{
  "error": {
    "code": "integrity_error",
    "message": "A user with this username already exists"
  }
}
```

> **The important part:** Duplicate registrations should not return `500`. They should return a conflict status and a clear error message.

---

## Creating an Admin User (for Local / Docker Runs)

After starting the app with:

```bash
docker compose up -d
```

Promote the first user (`id=1`) to admin inside the running `web` container:

```bash
docker compose exec web flask shell
```

In the Flask shell:

```python
from myproject.models import db, User

u = User.query.filter_by(id=1).first()
print(u.id, u.username, u.role)  # sanity check

u.role = "admin"
db.session.add(u)
db.session.commit()
```

Now user `id=1` is an admin and can create `game_sessions` via `POST /admin/sessions`.

---

## Example: Access Control Check (Admin vs Non‑Admin)

1. **Login as admin (`DebugAdmin001`)**

```bash
curl -i -X POST http://127.0.0 \
  -H "Content-Type: application/json" \
  -d '{"username":"DebugAdmin001","password":"<PASSWORD_HERE>"}'
```

From the JSON response, copy the `"access_token"` value into a shell variable:

```bash
export TOKEN_ADMIN=<ACCESS_TOKEN_FROM_RESPONSE>
```

2. **Create a game session as admin**

```bash
curl -i -X POST http://127.0.0 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN_ADMIN" \
  -d '{"player_name":"Player1","game_name":"Chess","score":100,"started_at":"2026-12-08T01:00:00Z","status":"active"}'
```

You should get `201 CREATED` and a JSON body with an `id` field, for example:

```json
{
  "id": 2,
  "player_name": "Player1",
  "game_name": "Chess"
}
```

Save that `id` (e.g., `2`) as `<SESSION_ID>`.

3. **Login as a non‑admin user (`DebugUser002`)**

```bash
curl -i -X POST http://127.0.0 \
  -H "Content-Type: application/json" \
  -d '{"username":"DebugUser002","password":"<PASSWORD_HERE>"}'
```

Copy this user’s `"access_token"` into another variable:

```bash
export TOKEN_USER=<ACCESS_TOKEN_FROM_RESPONSE>
```

4. **Compare admin vs non‑admin access**

Admin tries to access the session (allowed):

```bash
curl -i -X GET http://127.0.0<SESSION_ID> \
  -H "Authorization: Bearer $TOKEN_ADMIN"
```

Non‑admin tries to access the same session (should be blocked):

```bash
curl -i -X GET http://127.0.0<SESSION_ID> \
  -H "Authorization: Bearer $TOKEN_USER"
```

**Expected behavior:**
- Admin `GET` returns `200 OK` with the session JSON.
- Non‑admin `GET` returns `403 FORBIDDEN` (or `404 NOT FOUND`, depending on your design), and does not return the admin’s session data.

---

## Common Issues

### `500` on `/register` with `relation "users" does not exist`

If you see a `500` error and the logs show a Postgres error like:

```text
sqlalchemy.exc.ProgrammingError: (psycopg.errors.UndefinedTable) relation "users" does not exist
```

This usually means:
- The app can reach the database ✅
- The database schema has not been created ❌

**Fix:**
1. Make sure migrations exist in the image (the `Dockerfile` includes):
```dockerfile
COPY migrations ./migrations
```
2. Run:
```bash
docker compose exec web bash -lc 'export FLASK_APP=wsgi.py && flask db upgrade'
```
3. Retry the `/register` tests above.

---

## Development Notes

- The `web` service is built from the local `Dockerfile`:
```yaml
services:
  web:
    image: game-sessions-backend
    build: .
    ports:
      - "8000:8000"
```

- Gunicorn runs the app on port `8000` inside the container:
```dockerfile
CMD gunicorn --bind "0.0.0.0:8000" wsgi:app
```

- The database connection string used in Docker is (credentials can be changed in `docker-compose.yml` or `.env`):
```text
postgresql+psycopg://testAdmin:******@db:5432/appdb
```
