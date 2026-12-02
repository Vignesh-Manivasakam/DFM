"""
Core background job dispatch wrapper.

Provides a unified interface for scheduling background work onto Celery queues,
deferring dispatch until the current database transaction commits.
"""

import uuid
from typing import Any

from celery.exceptions import NotRegistered
from django.conf import settings
from django.db import transaction
from django.utils.module_loading import import_string

from .constants import QUEUES

__all__ = ["QUEUES", "enqueue"]


def enqueue(task_path: str, *args: Any, queue: str = "cpu", **kwargs: Any) -> str:
    """
    Enqueue a background task onto a designated queue.

    The task dispatch is deferred using `transaction.on_commit` so that
    background workers only process work after enclosing database operations
    have successfully committed.

    In eager mode (e.g., during test runs with CELERY_TASK_ALWAYS_EAGER=True),
    the task executes synchronously when the transaction commits.

    Args:
        task_path: Dotted path of the Celery task (e.g. 'core.tasks.ping').
        *args: Positional arguments forwarded to the task.
        queue: Target queue name. Must be one of QUEUES ('cpu', 'ai', 'gpu').
        **kwargs: Keyword arguments forwarded to the task. May include 'task_id'.

    Returns:
        str: Celery task ID (UUID string).

    Raises:
        ValueError: If `queue` is not in `QUEUES`.
        NotRegistered: In eager mode, if the task path cannot be resolved.
        TypeError: In eager mode, if the resolved target is not callable.
    """
    if queue not in QUEUES:
        raise ValueError(f"Unknown queue '{queue}'. Must be one of {QUEUES}")

    task_id: str = str(kwargs.pop("task_id", None) or uuid.uuid4())

    def _dispatch() -> None:
        try:
            from config.celery import app
        except ImportError:
            from celery import current_app as app

        is_eager = getattr(settings, "CELERY_TASK_ALWAYS_EAGER", False) or getattr(
            app.conf, "task_always_eager", False
        )

        if is_eager:
            task = None
            try:
                task = import_string(task_path)
            except (ImportError, AttributeError):
                pass

            if task is None:
                task = app.tasks.get(task_path)

            if task is None:
                raise NotRegistered(
                    f"Task '{task_path}' is not registered or cannot be imported in eager mode."
                )

            if hasattr(task, "apply") and callable(task.apply):
                task.apply(args=args, kwargs=kwargs, task_id=task_id)
            elif callable(task):
                task(*args, **kwargs)
            else:
                raise TypeError(f"Task '{task_path}' is not callable.")
        else:
            app.send_task(
                task_path,
                args=args,
                kwargs=kwargs,
                queue=queue,
                task_id=task_id,
            )

    transaction.on_commit(_dispatch)
    return task_id
