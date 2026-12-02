"""
Celery application configuration for DFM Engineering Review Platform.

Worker commands:
- Development (Windows, all queues):
    uv run celery -A config worker -Q cpu,ai,gpu --pool=solo -l info
- Production (Linux, separate CPU/AI vs GPU workers):
    # Worker 1: CPU conversions and I/O-bound AI provider calls (concurrency: 4)
    celery -A config worker -Q cpu,ai -c 4 -l info
    # Worker 2: Local GPU model execution (strictly concurrency 1)
    celery -A config worker -Q gpu -c 1 -l info
"""

import os

from celery import Celery

# Set default Django settings module for 'celery' program.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")

# Configure Celery using settings from Django settings.py with 'CELERY_' prefix.
app.config_from_object("django.conf:settings", namespace="CELERY")

# Autodiscover task modules (tasks.py) in all registered Django apps.
app.autodiscover_tasks()

__all__ = ("app",)
