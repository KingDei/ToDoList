FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv/taskflow
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt "gunicorn>=23,<26" \
    && useradd --system --create-home taskflow \
    && mkdir instance && chown taskflow:taskflow instance
COPY app.py .
COPY templates/ templates/
COPY static/ static/
USER taskflow
EXPOSE 8000
CMD ["sh", "-c", "python -m flask --app app init-db && exec gunicorn --bind 0.0.0.0:8000 app:app"]
