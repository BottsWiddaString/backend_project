# myproject/README.MD

## Project description
    * A simple backend for learning professional GitHub workflow.

## Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/BottsWiddaString/backend_project.git
   cd backend_project
   ```

2. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:
   ```bash
   flask run
   ```

## Environment variables

Create a `.env` file in the project root (do not commit this file).  
It should define at least:

- `JWT_SECRET` – Secret string used to sign JWTs; can be any random string
- `INTERNAL_SERVICE_TOKEN` – Secret string used between services; can be random string
- `DATABASE_URL` - SQLAlchemy database URL eg. sqlite:///dev_db.db
- `JWT_LIFETIME_MINUTES` - A expiry on JWT tokens in minutes.
- `ENV_TEST`- A status message to show that .env has loaded

## Database migrations

This project will use Flask-Migrate (Alembic) for database migrations.

After the first model is added, migrations will be managed with commands like:

```bash
flask db init       # only once, to set up migrations folder
flask db migrate    # generate a new migration
flask db upgrade    # apply migrations to the database
```
Right now, there are no migrations or models yet.