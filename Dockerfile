FROM python:3.12.8-slim AS python

WORKDIR /app

COPY pyproject.toml ./
COPY app/__init__.py ./app/__init__.py


FROM python AS runtime-dependencies

RUN pip install --no-cache-dir . \
    && pip check


FROM runtime-dependencies AS development-dependencies

RUN pip install --no-cache-dir ".[dev]" \
    && pip check


FROM runtime-dependencies AS e2e-dependencies

RUN pip install --no-cache-dir ".[e2e]" \
    && pip check


FROM runtime-dependencies AS base

COPY app ./app
COPY alembic.ini ./
COPY migrations ./migrations


FROM development-dependencies AS unit-tests

COPY app ./app
COPY alembic.ini ./
COPY migrations ./migrations
COPY pytest.ini ./
COPY Dockerfile ./
COPY .env.example ./
COPY docker-compose.yml ./
COPY docker-compose.prod.yml ./
COPY docker-compose.ci.yml ./
COPY Caddyfile ./
COPY AGENTS.md ./
COPY README.md ./
COPY .github ./.github
COPY docs ./docs
COPY tests ./tests
COPY tools ./tools

CMD ["sh", "-c", "python -m coverage run -m unittest discover tests && python -m coverage report"]


FROM e2e-dependencies AS e2e-tests

RUN apt-get update \
    && apt-get install --yes --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/*

COPY app ./app
COPY alembic.ini ./
COPY migrations ./migrations

RUN python -m playwright install --with-deps chromium

COPY pytest.ini ./
COPY tests ./tests

CMD ["python", "-m", "pytest", "tests/e2e", "--browser", "chromium"]


FROM base AS runtime

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
