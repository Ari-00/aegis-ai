FROM python:3.12-slim
WORKDIR /app
RUN useradd -m aegis && mkdir private && chown aegis private
COPY requirements.lock requirements-postgres.txt .
RUN pip install --no-cache-dir -r requirements.lock -r requirements-postgres.txt
COPY backend backend
USER aegis
CMD ["uvicorn","backend.app.main:app","--host","0.0.0.0","--no-access-log"]
