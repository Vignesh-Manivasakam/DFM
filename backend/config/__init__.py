"""
Config package initialization for DFM.

Imports and exposes the Celery application instance so that Celery shared tasks
and worker processes load it automatically on startup.
"""

from config.celery import app as celery_app

__all__ = ("celery_app",)
