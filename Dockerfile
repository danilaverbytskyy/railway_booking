FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .

# миграции и collectstatic можно делать при старте контейнера,
# но для начала давай только запуск сервера
ENV PORT=8080

CMD ["sh", "-c", "gunicorn config.wsgi:application -b 0.0.0.0:${PORT} --workers 3"]
