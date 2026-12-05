# ---- base: Python and the runtime dependencies ----
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt


# ---- test: runs the unit tests and writes a coverage report; a failing test fails the build ----
FROM base AS test

COPY requirements-dev.txt .
RUN pip install -r requirements-dev.txt

COPY app.py test_app.py ./
RUN python -m pytest -v -p no:cacheprovider --cov=app --cov-report=term-missing --cov-report=xml:/app/coverage.xml


# ---- runtime: the final image that gets deployed ----
FROM base AS runtime
LABEL org.opencontainers.image.source="https://github.com/hari-141-py/task-tracker"

# Run as a non-root user inside the container
RUN useradd --create-home --uid 10001 appuser

COPY app.py .

USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=3)"

# One worker with several threads: tasks live in memory, so multiple worker
# processes would each hold a different copy of the data.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "app:app"]
