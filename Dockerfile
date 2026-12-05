FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py server.py ./
COPY data/neologisms.json data/sentiment.json data/

# OPENAI_API_KEY와 APP_TOKEN은 Cloud Run 환경변수(Secret Manager)로 넣습니다.
CMD exec uvicorn server:app --host 0.0.0.0 --port ${PORT:-8080}
