FROM python:3.12-slim AS source

WORKDIR /app

COPY pyproject.toml ./
COPY app ./app
COPY alembic.ini ./
COPY migrations ./migrations


FROM source AS base

RUN pip install --no-cache-dir .


FROM base AS unit-tests

RUN pip install --no-cache-dir ".[dev]"

COPY pytest.ini ./
COPY tests ./tests
COPY tools ./tools

CMD ["python", "-m", "unittest", "discover", "tests"]


FROM source AS e2e-tests

RUN apt-get update \
    && apt-get install --yes --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir ".[e2e]" \
    && python -m playwright install --with-deps chromium

COPY pytest.ini ./
COPY tests ./tests

CMD ["python", "-m", "pytest", "tests/e2e", "--browser", "chromium"]


FROM base AS runtime

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
