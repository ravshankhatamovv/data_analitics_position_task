import os

from celery import Celery
from celery_tasks.worker import print_something
from celery.schedules import crontab
from kombu import Queue
import pytz

CELERY_BROKER_URL = "redis://redis-cache-task:6379/0"  # Use Redis as the broker
CELERY_RESULT_BACKEND = "redis://redis-cache-task:6379/1"  # Store results in Redis

app = Celery("tasks", broker=CELERY_BROKER_URL)
app.conf.broker_url = os.environ.get("CELERY_BROKER_URL", CELERY_BROKER_URL)
app.conf.result_backend = os.environ.get("CELERY_RESULT_BACKEND", CELERY_RESULT_BACKEND)

# TIMEZONE
app.conf.timezone = "Asia/Tashkent"
app.conf.enable_utc = False

app.conf.task_default_queue = "default"
app.conf.task_queues = (
    Queue("default"),

)

uzb_tz = pytz.timezone("Asia/Tashkent")

app.conf.beat_schedule = {

    "daily-analytics-rebuild": {
        "task": "celery_tasks.worker.nightly_analytics_rebuild",
        "schedule": crontab(hour=0, minute=1),
    },
  
}


