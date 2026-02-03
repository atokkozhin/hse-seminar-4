from celery import Celery  # type: ignore[import-not-found]

from .settings import CELERY_BROKER_URL, CELERY_RESULT_BACKEND


celery_app = Celery(
    "hse-lesson4",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    include=["worker.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "demo-ping-every-10s": {
            "task": "worker.tasks.ping",
            "schedule": 10.0,
        },
    },
)
