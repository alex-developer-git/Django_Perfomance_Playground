import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Django_Perfomance_Playground.settings")

app = Celery("Django_Perfomance_Playground")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()