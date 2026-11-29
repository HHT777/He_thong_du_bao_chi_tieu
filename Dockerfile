FROM python:3.11-slim-bookworm AS builder

WORKDIR /build
COPY pyproject.toml ./
COPY src/ ./src/
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir .

FROM python:3.11-slim-bookworm

ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production \
    BUDGET_DATABASE_URL=sqlite:////data/budget.db \
    BUDGET_HOST=0.0.0.0
WORKDIR /app
RUN groupadd --system --gid 10001 budget \
    && useradd --system --uid 10001 --gid budget --home-dir /app --no-create-home budget \
    && mkdir -p /data \
    && chown budget:budget /data
COPY --from=builder /opt/venv /opt/venv
COPY --chown=budget:budget app/ ./app/
COPY --chown=budget:budget web/ ./web/
COPY --chown=budget:budget migrations/ ./migrations/
COPY --chown=budget:budget scripts/tasks.py ./scripts/tasks.py
COPY --chown=budget:budget alembic.ini ./alembic.ini
COPY --chown=budget:budget artifacts/models/active.joblib artifacts/models/active.json ./artifacts/models/
COPY --chown=budget:budget artifacts/results/reproduction.json artifacts/results/e4_robustness.json artifacts/results/external_berka.json ./artifacts/results/

USER budget
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=60s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=2).read()" || exit 1
CMD ["python", "scripts/tasks.py", "run"]
