from celery import Celery
from app.config import settings

celery_app = Celery(
    "idp_worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/Madrid",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    # Limitar concurrencia para servidor modesto
    worker_concurrency=2,
    # Timeouts
    task_soft_time_limit=300,  # 5 min soft
    task_time_limit=600,       # 10 min hard
)

celery_app.autodiscover_tasks(["app.workers"])
