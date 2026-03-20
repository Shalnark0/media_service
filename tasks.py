from services.media import process_mediafiles
from celery import Celery

celery_app = Celery("tasks", broker="redis://localhost:6379/0")

@celery_app.task
def handle_media_task(file_task: str):
    return process_mediafiles(file_task)