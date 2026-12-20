FROM python:3.13-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r week8/requirements.txt && \
    mkdir -p week6/data && cp -R week8/sample week6/data/workloads
ENV PYTHONPATH=/app:/app/week6:/app/week7 ANONYMIZED_TELEMETRY=False
CMD ["uvicorn", "week8.api:app", "--host", "0.0.0.0", "--port", "8000"]
