FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py expense_service.py database.py schema.sql ./
COPY templates/ templates/
EXPOSE 8000
CMD ["sh", "-c", "python -c \"import database; conn = database.connect(); conn.execute(open('schema.sql').read()); conn.commit(); conn.close()\" && gunicorn --bind 0.0.0.0:8000 app:app"]