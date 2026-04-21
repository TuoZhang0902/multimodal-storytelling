FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY story_worker ./story_worker
COPY main.py .
EXPOSE 8001
ENV PORT=8001
ENV ROOT_PATH=/proxy/8001
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]


