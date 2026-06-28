# Dockerfile for sample services
FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir pyyaml

COPY . .

# Default command (will be overridden by docker-compose)
CMD ["python", "-u", "services/api_gateway.py"]
