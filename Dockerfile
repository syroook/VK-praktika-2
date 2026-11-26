FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY telemetry.py schema.sql ./
ENV PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
EXPOSE 8080
