FROM python:3.12-slim
WORKDIR /backend_project

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY wsgi.py .
COPY myproject ./myproject
COPY migrations ./migrations

CMD gunicorn --bind "0.0.0.0:8000" wsgi:app