"""
Core diagnostic and baseline Celery tasks.
"""

from celery import shared_task

__all__ = ["ping"]


@shared_task(name="core.tasks.ping")
def ping() -> str:
    """
    Diagnostic task that returns 'pong'.

    Used for worker verification, health probes, and as a pattern template.
    """
    return "pong"
