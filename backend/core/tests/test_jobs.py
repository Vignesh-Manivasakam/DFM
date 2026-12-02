"""
Tests for Celery configuration, background job dispatch wrapper,
and constants (Milestone 5 / US-007).

Test cases:
- TC-007-01: enqueue("core.tasks.ping") with django_capture_on_commit_callbacks(execute=True)
             executes ping once upon transaction commit.
- TC-007-02: enqueue(..., queue="bad") raises ValueError.
- TC-007-03: enqueue inside a rolled-back transaction does NOT execute the task.
- TC-007-04: JobStatus.values == ["pending", "running", "completed", "failed"].
- TC-007-05: Diagnostic ping task execution directly, via Celery interface, and worker simulation.
- Additional tests: Argument forwarding (*args, **kwargs), custom task_id preservation,
                    QUEUES tuple validation, and Celery settings eager configuration under pytest.
"""

import uuid
from typing import Any

import pytest
from django.conf import settings
from django.db import models, transaction

import core.tasks
from core.constants import JobStatus
from core.jobs import QUEUES, enqueue
from core.tasks import ping

# ==============================================================================
# TC-007-01: Enqueue Execution on Transaction Commit
# ==============================================================================


@pytest.mark.django_db
def test_tc_007_01_enqueue_executes_ping_on_commit(
    django_capture_on_commit_callbacks: Any,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TC-007-01: Given eager mode in tests, when enqueue("core.tasks.ping") runs inside
    TestCase/transaction.atomic and the transaction commits, then the task executes once.
    """
    call_log: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
    original_ping = core.tasks.ping

    def spy_ping(*args: Any, **kwargs: Any) -> str:
        call_log.append((args, kwargs))
        return original_ping(*args, **kwargs)

    monkeypatch.setattr("core.tasks.ping", spy_ping)

    with transaction.atomic():
        with django_capture_on_commit_callbacks(execute=True) as callbacks:
            task_id = enqueue("core.tasks.ping")
            # Enqueue returns valid UUID string synchronously prior to commit
            assert isinstance(task_id, str)
            assert uuid.UUID(task_id)
            # Before commit / capture context exit: ping has not executed
            assert len(call_log) == 0

    # Exiting capture context triggers transaction.on_commit callbacks
    assert len(callbacks) == 1
    assert len(call_log) == 1
    assert call_log[0] == ((), {})


@pytest.mark.django_db(transaction=True)
def test_tc_007_01_enqueue_real_transaction_commit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TC-007-01 (Real DB Commit): Under transaction=True, exiting transaction.atomic()
    commits to the database and automatically triggers the on_commit callback.
    """
    call_log: list[str] = []

    def spy_ping(*args: Any, **kwargs: Any) -> str:
        call_log.append("executed")
        return "pong"

    monkeypatch.setattr("core.tasks.ping", spy_ping)

    with transaction.atomic():
        task_id = enqueue("core.tasks.ping", queue="cpu")
        assert isinstance(task_id, str)
        # Inside atomic block, task has not fired yet
        assert len(call_log) == 0

    # Clean exit from atomic block commits: task executes immediately
    assert len(call_log) == 1


# ==============================================================================
# TC-007-02: Queue Validation
# ==============================================================================


@pytest.mark.parametrize(
    "invalid_queue",
    [
        "bad",
        "other",
        "",
        None,
        "default",
        "celery",
        "priority",
        "CPU",  # Case-sensitive check
        123,
    ],
)
def test_tc_007_02_enqueue_invalid_queue_raises_value_error(invalid_queue: Any) -> None:
    """
    TC-007-02: Given queue not in QUEUES, ValueError is raised immediately.
    """
    with pytest.raises(ValueError, match=r"Unknown queue.*Must be one of"):
        enqueue("core.tasks.ping", queue=invalid_queue)


@pytest.mark.parametrize("valid_queue", ["cpu", "ai", "gpu"])
@pytest.mark.django_db
def test_tc_007_02_enqueue_valid_queues_accepted(
    valid_queue: str,
    django_capture_on_commit_callbacks: Any,
) -> None:
    """
    Verify all architectural queues ('cpu', 'ai', 'gpu') are accepted without error.
    """
    with transaction.atomic():
        with django_capture_on_commit_callbacks(execute=True):
            task_id = enqueue("core.tasks.ping", queue=valid_queue)
            assert isinstance(task_id, str)
            assert uuid.UUID(task_id)


def test_tc_007_02_queues_tuple_definition() -> None:
    """
    Verify QUEUES is defined as an immutable tuple with exactly ('cpu', 'ai', 'gpu').
    """
    assert isinstance(QUEUES, tuple)
    assert QUEUES == ("cpu", "ai", "gpu")


# ==============================================================================
# TC-007-03: Transaction Rollback Discards Task
# ==============================================================================


@pytest.mark.django_db
def test_tc_007_03_enqueue_rollback_exception_discards_task(
    django_capture_on_commit_callbacks: Any,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TC-007-03: When a transaction aborts via an unhandled exception,
    the on_commit callback is discarded and the task never executes.
    """
    called: list[int] = []
    monkeypatch.setattr("core.tasks.ping", lambda *a, **kw: called.append(1))

    with transaction.atomic():
        with django_capture_on_commit_callbacks(execute=True) as callbacks:
            try:
                with transaction.atomic():
                    enqueue("core.tasks.ping")
                    raise RuntimeError("Simulated transaction failure")
            except RuntimeError:
                pass

            # Inner atomic block rolled back: callback must be purged
            assert len(called) == 0

    assert len(callbacks) == 0
    assert len(called) == 0


@pytest.mark.django_db(transaction=True)
def test_tc_007_03_enqueue_rollback_set_rollback_discards_task(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    TC-007-03 (set_rollback): Inside a real transaction, calling transaction.set_rollback(True)
    discards the pending callback upon exiting the atomic block.
    """
    called: list[int] = []
    monkeypatch.setattr("core.tasks.ping", lambda *a, **kw: called.append(1))

    with transaction.atomic():
        enqueue("core.tasks.ping")
        transaction.set_rollback(True)

    # Transaction rolled back: callback was never invoked
    assert len(called) == 0


# ==============================================================================
# TC-007-04: JobStatus Values and TextChoices
# ==============================================================================


def test_tc_007_04_job_status_values() -> None:
    """
    TC-007-04: JobStatus.values are exactly ['pending', 'running', 'completed', 'failed'].
    """
    assert JobStatus.values == ["pending", "running", "completed", "failed"]


def test_tc_007_04_job_status_enum_members_and_labels() -> None:
    """
    Verify JobStatus is a TextChoices subclass with expected members, string equality, and labels.
    """
    assert issubclass(JobStatus, models.TextChoices)

    assert JobStatus.PENDING == "pending"
    assert JobStatus.RUNNING == "running"
    assert JobStatus.COMPLETED == "completed"
    assert JobStatus.FAILED == "failed"

    assert JobStatus.PENDING.label == "Pending"
    assert JobStatus.RUNNING.label == "Running"
    assert JobStatus.COMPLETED.label == "Completed"
    assert JobStatus.FAILED.label == "Failed"

    expected_choices = [
        ("pending", "Pending"),
        ("running", "Running"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]
    assert list(JobStatus.choices) == expected_choices


# ==============================================================================
# TC-007-05: Diagnostic Task & Worker Simulation
# ==============================================================================


def test_tc_007_05_diagnostic_ping_callable_directly() -> None:
    """
    TC-007-05 (Direct): Diagnostic ping task returns 'pong' when invoked directly.
    """
    assert ping() == "pong"


def test_tc_007_05_diagnostic_ping_celery_task_interface() -> None:
    """
    TC-007-05 (Celery Interface): Verify ping task name and synchronous execution via .apply().
    """
    assert hasattr(ping, "apply")
    assert ping.name == "core.tasks.ping"

    result = ping.apply()
    assert result.get() == "pong"
    assert result.status == "SUCCESS"


# ==============================================================================
# Argument Forwarding, Custom Task IDs, and Settings
# ==============================================================================


@pytest.mark.django_db
def test_enqueue_forwards_args_and_kwargs(
    django_capture_on_commit_callbacks: Any,
) -> None:
    """
    Verify positional arguments and keyword arguments are forwarded cleanly to the target task.
    """
    received: list[tuple[tuple[Any, ...], dict[str, Any]]] = []

    def mock_task(*args: Any, **kwargs: Any) -> str:
        received.append((args, kwargs))
        return "success"

    from config.celery import app as celery_app

    task_name = "core.tasks.test_args_forwarding"
    celery_app.tasks.register(celery_app.task(mock_task, name=task_name))

    with transaction.atomic():
        with django_capture_on_commit_callbacks(execute=True):
            task_id = enqueue(
                task_name,
                "version-uuid-1",
                42,
                queue="cpu",
                format="pdf",
                dpi=300,
            )
            assert isinstance(task_id, str)

    assert len(received) == 1
    args, kwargs = received[0]
    assert args == ("version-uuid-1", 42)
    assert kwargs == {"format": "pdf", "dpi": 300}


@pytest.mark.django_db
def test_enqueue_custom_task_id(
    django_capture_on_commit_callbacks: Any,
) -> None:
    """
    Verify callers can supply a custom task_id (e.g. for pre-allocation in database records).
    """
    custom_id = "test-custom-task-uuid-98765"
    with transaction.atomic():
        with django_capture_on_commit_callbacks(execute=True):
            returned_id = enqueue("core.tasks.ping", task_id=custom_id)
            assert returned_id == custom_id


def test_celery_settings_eager_under_pytest() -> None:
    """
    Verify Django settings for Celery ensure eager synchronous execution during pytest runs.
    """
    assert settings.CELERY_TASK_ALWAYS_EAGER is True
    assert settings.CELERY_TASK_EAGER_PROPAGATES is True
    assert settings.CELERY_BROKER_URL == settings.REDIS_URL
    assert settings.CELERY_RESULT_BACKEND == settings.REDIS_URL
    assert settings.CELERY_TASK_TIME_LIMIT == 900
    assert settings.CELERY_TASK_ACKS_LATE is True
    assert settings.CELERY_WORKER_PREFETCH_MULTIPLIER == 1


# ==============================================================================
# US-007 Regression: Eager Mode Resolution & Non-Callable Rejection
# ==============================================================================


@pytest.mark.django_db(transaction=True)
def test_tc_007_eager_unregistered_task_raises_not_registered(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Regression: In eager mode, enqueueing an unresolvable task path ('non.existent.task')
    must raise (NotRegistered, ImportError) upon transaction commit and make NO network
    calls to Redis.
    """
    import socket
    from unittest.mock import MagicMock

    from celery.exceptions import NotRegistered

    from config.celery import app as celery_app

    mock_send = MagicMock()
    monkeypatch.setattr(celery_app, "send_task", mock_send)
    mock_socket_connect = MagicMock()
    monkeypatch.setattr(socket.socket, "connect", mock_socket_connect)

    with pytest.raises((NotRegistered, ImportError)):
        with transaction.atomic():
            enqueue("non.existent.task")

    mock_send.assert_not_called()
    mock_socket_connect.assert_not_called()


@pytest.mark.django_db(transaction=True)
def test_tc_007_eager_non_existent_func_in_valid_module_raises_not_registered(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Regression: In eager mode, enqueueing a non-existent function in a valid module
    ('core.tasks.non_existent_func') must raise (NotRegistered, AttributeError, ImportError)
    upon transaction commit and make NO network calls to Redis.
    """
    import socket
    from unittest.mock import MagicMock

    from celery.exceptions import NotRegistered

    from config.celery import app as celery_app

    mock_send = MagicMock()
    monkeypatch.setattr(celery_app, "send_task", mock_send)
    mock_socket_connect = MagicMock()
    monkeypatch.setattr(socket.socket, "connect", mock_socket_connect)

    with pytest.raises((NotRegistered, AttributeError, ImportError)):
        with transaction.atomic():
            enqueue("core.tasks.non_existent_func")

    mock_send.assert_not_called()
    mock_socket_connect.assert_not_called()


@pytest.mark.django_db(transaction=True)
def test_tc_007_eager_non_callable_target_raises_type_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Regression: In eager mode, enqueueing a non-callable target object
    ('core.constants.QUEUES') must raise TypeError upon transaction commit
    and make NO network calls to Redis.
    """
    import socket
    from unittest.mock import MagicMock

    from config.celery import app as celery_app

    mock_send = MagicMock()
    monkeypatch.setattr(celery_app, "send_task", mock_send)
    mock_socket_connect = MagicMock()
    monkeypatch.setattr(socket.socket, "connect", mock_socket_connect)

    with pytest.raises(TypeError, match=r"Task 'core\.constants\.QUEUES' is not callable"):
        with transaction.atomic():
            enqueue("core.constants.QUEUES")

    mock_send.assert_not_called()
    mock_socket_connect.assert_not_called()
