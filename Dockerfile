# 1. Official, slim Python image (same version as CI)
FROM python:3.12-slim

# 2. No .pyc files, logs printed immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Working directory inside the image
WORKDIR /app

# 4. Dependencies first -> layer cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Application code last (changes often)
COPY app ./app

# 6. Non-root user + folder for the default SQLite DB
RUN useradd --create-home appuser \
    && mkdir -p /app/data \
    && chown appuser /app/data
USER appuser

# 7. Document the port and start the server
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
