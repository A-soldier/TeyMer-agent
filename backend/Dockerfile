FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml ./
COPY teymer ./teymer
COPY gateway ./gateway
COPY channels ./channels

RUN pip install --no-cache-dir .

EXPOSE 8001
CMD ["uvicorn", "gateway.app:app", "--host", "0.0.0.0", "--port", "8001"]
