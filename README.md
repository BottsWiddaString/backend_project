# Backend Project

A simple backend for learning a professional GitHub workflow.

## Prerequisites
* Python 3.x
* Docker and Docker Compose (optional, for containerized setup)

## Local Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/BottsWiddaString/backend_project.git
   cd backend_project
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   Copy `.env.example` to `.env` in the project root (do not commit `.env`) and fill in the required values:
   * `JWT_SECRET` – Secret string used to sign JWTs (can be any random string).
   * `INTERNAL_SERVICE_TOKEN` – Secret string used for service-to-service communication.
   * `DATABASE_URL` – SQLAlchemy database URL (e.g., `sqlite:///dev_db.db`).
   * `JWT_LIFETIME_MINUTES` – Expiry time of JWT tokens in minutes.
   * `ENV_TEST` – A status message to verify that `.env` has loaded.

5. **Run the application:**
   ```bash
   flask run
   ```

## Running with Docker Compose

> **Note:** In Docker Compose, `DATABASE_URL` and `JWT_SECRET` are overridden by `docker-compose.yml`, though you still need your `.env` file present in the project root.

### Start the app and database
From the project root (where `docker-compose.yml` lives):
```bash
docker compose up
```

### Stop the containers (preserving database volume)
From the project root:
```bash
docker compose down
```
