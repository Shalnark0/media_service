from celery import Celery
import os

# Получаем адрес Redis из переменных окружения
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "worker",
    broker=REDIS_URL,
    backend=REDIS_URL
)

celery_app.conf.update(task_track_started=True)
