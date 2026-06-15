FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir uv
COPY pyproject.toml README.md ./
RUN uv pip install --system .

COPY . .

CMD ["celery", "-A", "app.tasks.celery_app:celery_app", "worker", "--loglevel=INFO"]

