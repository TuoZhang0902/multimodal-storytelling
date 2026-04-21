FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY image_worker ./image_worker
COPY workflows ./workflows
COPY main.py .
EXPOSE 8002
ENV PORT=8002
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8002"]
