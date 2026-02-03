import os
from dotenv import load_dotenv

load_dotenv()

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
TOPIC = os.getenv("TOPIC", "events.likes")
DLQ_TOPIC = os.getenv("DLQ_TOPIC", "events.likes.dlq")
PG_DSN = os.getenv("PG_DSN", "postgresql://app:pass@localhost:5432/app")
CONSUMER_GROUP = os.getenv("CONSUMER_GROUP", "likes-worker")

CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/1")
