"""
Core constants and shared choices for DFM platform.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _

__all__ = ["JobStatus", "QUEUES"]

QUEUES: tuple[str, ...] = ("cpu", "ai", "gpu")


class JobStatus(models.TextChoices):
    """
    Standard lifecycle status for asynchronous background jobs.

    Matches architecture §2, §3.7 and tech-stack DR-04.
    """

    PENDING = "pending", _("Pending")
    RUNNING = "running", _("Running")
    COMPLETED = "completed", _("Completed")
    FAILED = "failed", _("Failed")
