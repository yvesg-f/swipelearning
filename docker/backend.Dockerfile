FROM python:3.12-slim

WORKDIR /app

COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Code kommt via volume rein (siehe docker-compose), optional auch COPY:
# COPY backend /app

EXPOSE 8000