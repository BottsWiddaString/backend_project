# Game Sessions Backend

A Flask API for managing users and game sessions. This service runs in Docker with PostgreSQL and uses Flask-Migrate / Alembic for database migrations.

---

## Requirements

- Docker and Docker Compose installed
- `curl` (or a REST client like Postman)
- (Optional) Python + virtualenv if you want to run tests locally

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
curl -i http://127.0.0.1:8000/health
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
curl -i -X POST http://127.0.0.1:8000/register \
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
curl -i -X POST http://127.0.0.1:8000/register \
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

### 3. Login user 1
```bash
curl -i -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"DebugAdmin001","password":"SomePassword123"}'
```


> **The important part:** Duplicate registrations should not return `500`. They should return a conflict status and a clear error message.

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

- The database connection string used in Docker is (credentials can be changed in `docker-compose.yml`):
```text
postgresql+psycopg://testAdmin:******@db:5432/appdb
```
