FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Every dependency ships a prebuilt wheel (PyMySQL is pure Python), so no
# compiler or MySQL client headers are needed in the image.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY alembic.ini .
COPY alembic ./alembic
COPY app ./app

RUN useradd --create-home --uid 10001 appuser
USER appuser

# PORT is set by the host (Render uses 10000); 8000 is the local default.
ENV PORT=8000
EXPOSE 8000

# On every start: apply migrations, seed demo data if SEED_DEMO_DATA=true, then
# serve. Render's free tier has no pre-deploy step, so migrations run here.
# --forwarded-allow-ips trusts the host's proxy for X-Forwarded-Proto, so any
# redirect FastAPI issues keeps https.
CMD ["sh", "-c", "alembic upgrade head && python -m app.seed && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]
