"""
Adversarial stress-testing suite for Milestone 5 (US-007):
Job wrapper (`core.jobs.enqueue`), Celery transaction semantics, queue validation,
concurrency, and task ID handling.

Test Categories:
1. Transaction rollback boundary isolation (nested atomic, savepoints, set_rollback, autocommit).
2. Queue validation edge cases & fail-fast hook registration checks.
3. Concurrency, thread-safety, UUIDv4 uniqueness & collision resistance.
4. Custom task ID edge cases (unicode, long strings, falsy values, non-string types).
5. Eager vs non-eager dispatch fidelity and task argument forwarding.
"""

import concurrent.futures
import uuid
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from django.conf import settings
from django.db import connection, transaction

import core.tasks
from core.jobs import QUEUES, enqueue

# ==============================================================================
# Category 1: Transaction Rollback Boundary Isolation
# ==============================================================================


@pytest.mark.django_db(transaction=True)
def test_savepoint_rollback_inner_discards_callback_while_outer_commits(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Stress test nested savepoints:
    Outer atomic block contains inner atomic block.
    Outer enqueues Task A.
    Inner enqueues Task B and raises an exception that is handled in the outer block.
    Outer commits.
    VERIFY: Task A executes, Task B is DISCARDED (inner savepoint rolled back).
    """
    executed: list[str] = []

    def mock_task_a() -> str:
        executed.append("task_a")
        return "a"

    def mock_task_b() -> str:
        executed.append("task_b")
        return "b"

    monkeypatch.setattr(core.tasks, "ping", mock_task_a)

    from config.celery import app as celery_app

    task_b_name = "core.tasks.stress_task_b"
    celery_app.tasks.register(celery_app.task(mock_task_b, name=task_b_name))

    with transaction.atomic():
        id_a = enqueue("core.tasks.ping", queue="cpu")
        assert isinstance(id_a, str)

        try:
            with transaction.atomic():
                id_b = enqueue(task_b_name, queue="ai")
                assert isinstance(id_b, str)
                raise RuntimeError("Simulate inner savepoint failure")
        except RuntimeError:
            pass  # Handled: outer transaction remains healthy

        assert len(executed) == 0  # Neither has fired yet

    # Outer transaction committed cleanly:
    # Task A MUST have executed. Task B MUST NOT have executed.
    assert executed == ["task_a"]


@pytest.mark.django_db(transaction=True)
def test_set_rollback_in_inner_savepoint_discards_inner_preserves_outer() -> None:
    """
    Stress test calling transaction.set_rollback(True) inside an inner atomic block.
    The inner savepoint is marked for rollback without raising an exception.
    When exiting the inner block, the savepoint rolls back.
    The outer transaction commits cleanly.
    VERIFY: Inner task is discarded, outer task executes.
    """
    executed: list[str] = []

    from config.celery import app as celery_app

    def outer_fn() -> None:
        executed.append("outer")

    def inner_fn() -> None:
        executed.append("inner")

    celery_app.tasks.register(celery_app.task(outer_fn, name="core.tasks.stress_outer_sr"))
    celery_app.tasks.register(celery_app.task(inner_fn, name="core.tasks.stress_inner_sr"))

    with transaction.atomic():
        enqueue("core.tasks.stress_outer_sr", queue="cpu")

        with transaction.atomic():
            enqueue("core.tasks.stress_inner_sr", queue="ai")
            transaction.set_rollback(True)

        # Neither has executed before outer commit
        assert len(executed) == 0

    # Outer committed: only outer_fn must have fired
    assert executed == ["outer"]


@pytest.mark.django_db(transaction=True)
def test_multiple_nested_savepoints_with_interleaved_rollbacks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Stress test multiple nested savepoints with interleaved rollbacks:
    - Root (Task 1)
      - Child 1 (Task 2) -> succeeds
      - Child 2 (Task 3) -> raises & catches (rolls back)
      - Child 3 (Task 4) -> succeeds
    Commit Root.
    VERIFY: Tasks 1, 2, 4 execute. Task 3 is discarded.
    """
    executed: list[int] = []

    from config.celery import app as celery_app

    def make_task(num: int):
        def _task():
            executed.append(num)
            return num

        name = f"core.tasks.savepoint_task_{num}"
        celery_app.tasks.register(celery_app.task(_task, name=name))
        return name

    name1 = make_task(1)
    name2 = make_task(2)
    name3 = make_task(3)
    name4 = make_task(4)

    with transaction.atomic():
        enqueue(name1)

        with transaction.atomic():
            enqueue(name2)

        try:
            with transaction.atomic():
                enqueue(name3)
                raise ValueError("Rollback child 2")
        except ValueError:
            pass

        with transaction.atomic():
            enqueue(name4)

        assert len(executed) == 0

    assert executed == [1, 2, 4]


@pytest.mark.django_db(transaction=True)
def test_inner_savepoint_commits_but_outer_rolls_back_discards_all() -> None:
    """
    If inner atomic block completes cleanly, but outer atomic block subsequently
    raises an unhandled error, ALL callbacks across all levels must be discarded.
    """
    executed: list[str] = []

    from config.celery import app as celery_app

    def inner_task():
        executed.append("inner")

    def outer_task():
        executed.append("outer")

    celery_app.tasks.register(celery_app.task(inner_task, name="core.tasks.stress_inner"))
    celery_app.tasks.register(celery_app.task(outer_task, name="core.tasks.stress_outer"))

    try:
        with transaction.atomic():
            enqueue("core.tasks.stress_outer")
            with transaction.atomic():
                enqueue("core.tasks.stress_inner")
            raise RuntimeError("Fatal crash in outer transaction")
    except RuntimeError:
        pass

    assert len(executed) == 0


@pytest.mark.django_db(transaction=True)
def test_set_rollback_in_outer_transaction_aborts_callback() -> None:
    """
    Explicitly calling transaction.set_rollback(True) in outer transaction
    must suppress on_commit callback dispatch upon context exit.
    """
    executed: list[str] = []

    from config.celery import app as celery_app

    def test_task():
        executed.append("called")

    celery_app.tasks.register(celery_app.task(test_task, name="core.tasks.stress_set_rollback"))

    with transaction.atomic():
        enqueue("core.tasks.stress_set_rollback")
        assert len(executed) == 0
        transaction.set_rollback(True)

    assert len(executed) == 0


@pytest.mark.django_db(transaction=True)
def test_set_rollback_in_outer_after_inner_savepoint_succeeded() -> None:
    """
    Inner savepoint completed cleanly, but outer marks set_rollback(True).
    Both inner and outer tasks must be aborted.
    """
    executed: list[str] = []

    from config.celery import app as celery_app

    def test_task():
        executed.append("called")

    celery_app.tasks.register(
        celery_app.task(test_task, name="core.tasks.stress_set_rollback_multi")
    )

    with transaction.atomic():
        with transaction.atomic():
            enqueue("core.tasks.stress_set_rollback_multi")
        assert len(executed) == 0
        transaction.set_rollback(True)

    assert len(executed) == 0


@pytest.mark.django_db(transaction=True)
def test_set_rollback_between_enqueues_aborts_both() -> None:
    """
    If set_rollback(True) is invoked between two enqueue() calls in the same transaction,
    neither task must execute upon exiting the atomic block.
    """
    executed: list[str] = []

    from config.celery import app as celery_app

    def t1():
        executed.append("t1")

    def t2():
        executed.append("t2")

    celery_app.tasks.register(celery_app.task(t1, name="core.tasks.stress_mid_sr_1"))
    celery_app.tasks.register(celery_app.task(t2, name="core.tasks.stress_mid_sr_2"))

    with transaction.atomic():
        enqueue("core.tasks.stress_mid_sr_1")
        transaction.set_rollback(True)
        enqueue("core.tasks.stress_mid_sr_2")

    assert len(executed) == 0


@pytest.mark.django_db(transaction=True)
def test_enqueue_outside_atomic_block_executes_immediately(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    When autocommit is True (outside transaction.atomic), transaction.on_commit
    executes immediately upon invocation.
    """
    executed: list[str] = []

    def mock_ping():
        executed.append("ping_fired")
        return "pong"

    monkeypatch.setattr(core.tasks, "ping", mock_ping)

    assert transaction.get_autocommit() is True
    task_id = enqueue("core.tasks.ping", queue="cpu")

    assert isinstance(task_id, str)
    assert len(executed) == 1
    assert executed[0] == "ping_fired"


# ==============================================================================
# Category 2: Queue Validation Edge Cases & Hook Isolation
# ==============================================================================


@pytest.mark.parametrize(
    "adversarial_queue",
    [
        None,
        "",
        "CPU",
        "AI",
        "GPU",
        "cpu ",
        " cpu",
        "cpu\t",
        "cpu\n",
        "cpu\x00",
        "cpu\r\n",
        "default",
        "celery",
        "root",
        [],
        [1, 2],
        {},
        {"queue": "cpu"},
        ("cpu",),
        123,
        0,
        False,
        True,
        object(),
        b"cpu",
        1.0,
    ],
)
def test_queue_validation_rejects_adversarial_inputs(adversarial_queue: Any) -> None:
    """
    Every invalid input to `queue` (whitespace, casing, null bytes, non-str types,
    falsy values, tuples, booleans) must be rejected with ValueError.
    """
    with pytest.raises(ValueError, match=r"(?s)Unknown queue.*Must be one of"):
        enqueue("core.tasks.ping", queue=adversarial_queue)


@pytest.mark.django_db
def test_queue_validation_fails_fast_before_hook_registration() -> None:
    """
    Ensure ValueError is raised BEFORE entering or registering transaction hooks.
    If enqueue() fails validation, no on_commit hook must be queued on the connection.
    """
    initial_hooks = len(connection.run_on_commit)

    with transaction.atomic():
        with pytest.raises(ValueError):
            enqueue("core.tasks.ping", queue="INVALID_QUEUE")

        # Confirm connection.run_on_commit was not modified
        assert len(connection.run_on_commit) == initial_hooks

    assert len(connection.run_on_commit) == initial_hooks


@pytest.mark.django_db
def test_invalid_queue_does_not_pollute_subsequent_valid_enqueue(
    django_capture_on_commit_callbacks: Any,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    If a caller attempts an invalid enqueue, catches ValueError, and then does a valid enqueue,
    only the valid enqueue's callback is registered and executed.
    """
    executed: list[str] = []
    monkeypatch.setattr(core.tasks, "ping", lambda: executed.append("ping"))

    with transaction.atomic():
        with django_capture_on_commit_callbacks(execute=True) as callbacks:
            try:
                enqueue("core.tasks.ping", queue="bad_queue")
            except ValueError:
                pass

            assert len(callbacks) == 0

            # Now do a valid enqueue
            valid_id = enqueue("core.tasks.ping", queue="cpu")
            assert isinstance(valid_id, str)

    assert len(callbacks) == 1
    assert executed == ["ping"]


# ==============================================================================
# Category 3: Concurrency and Task ID Uniqueness
# ==============================================================================


@pytest.mark.django_db
def test_concurrency_and_uuid_uniqueness_under_thread_pool() -> None:
    """
    Spawn 100 concurrent threads calling enqueue().
    Verify:
    1. All returned task IDs are valid UUIDv4 strings.
    2. All 100 task IDs are 100% unique (no collisions).
    """
    num_workers = 10
    total_calls = 100
    task_ids: list[str] = []

    def worker_call(index: int) -> str:
        # Each thread enqueues with valid queue
        q = QUEUES[index % len(QUEUES)]
        return enqueue("core.tasks.ping", queue=q)

    with concurrent.futures.ThreadPoolExecutor(max_workers=num_workers) as executor:
        futures = [executor.submit(worker_call, i) for i in range(total_calls)]
        for f in concurrent.futures.as_completed(futures):
            task_ids.append(f.result())

    assert len(task_ids) == total_calls

    # Verify all are valid UUIDs
    for tid in task_ids:
        assert isinstance(tid, str)
        parsed = uuid.UUID(tid, version=4)
        assert str(parsed) == tid

    # Verify 100% uniqueness (no collisions)
    unique_ids = set(task_ids)
    assert len(unique_ids) == total_calls


@pytest.mark.django_db
def test_sequential_uuid_generation_burst() -> None:
    """
    Generate 1,000 task IDs sequentially in a tight loop.
    Verify 1,000 distinct UUIDv4 values.
    """
    total = 1000
    ids = [enqueue("core.tasks.ping", queue="cpu") for _ in range(total)]
    assert len(ids) == total
    assert len(set(ids)) == total
    for tid in ids:
        assert uuid.UUID(tid, version=4)


# ==============================================================================
# Category 4: Custom Task ID Edge Cases & Weird Formats
# ==============================================================================


@pytest.mark.django_db
@pytest.mark.parametrize(
    "custom_id",
    [
        "standard-custom-task-id-12345",
        "🔥-unicode-task-⚡-🚀",
        "a" * 2048,  # Extremely long string
        "special-chars-!@#$%^&*()_+-=[]{}|;':\",./<>?",
        "id with spaces inside",
        "id\twith\ttabs",
        "1234567890",
    ],
)
def test_custom_task_id_preservation(
    custom_id: str,
    django_capture_on_commit_callbacks: Any,
) -> None:
    """
    Verify weird/extreme string formats for custom task_id are preserved exactly as passed.
    """
    with transaction.atomic():
        with django_capture_on_commit_callbacks(execute=True):
            returned_id = enqueue("core.tasks.ping", task_id=custom_id)
            assert returned_id == custom_id


@pytest.mark.django_db
def test_custom_task_id_non_string_converted_to_str(
    django_capture_on_commit_callbacks: Any,
) -> None:
    """
    Passing an integer or UUID object as task_id should cleanly convert to string.
    """
    with transaction.atomic():
        with django_capture_on_commit_callbacks(execute=True):
            id_int = enqueue("core.tasks.ping", task_id=123456)
            assert id_int == "123456"

            my_uuid = uuid.uuid4()
            id_uuid = enqueue("core.tasks.ping", task_id=my_uuid)
            assert id_uuid == str(my_uuid)


@pytest.mark.django_db
@pytest.mark.parametrize("falsy_id", [None, ""])
def test_custom_task_id_falsy_generates_new_uuid(
    falsy_id: Any,
    django_capture_on_commit_callbacks: Any,
) -> None:
    """
    Passing task_id=None or task_id="" must generate a new non-empty UUIDv4 string
    rather than returning None or empty string.
    """
    with transaction.atomic():
        with django_capture_on_commit_callbacks(execute=True):
            returned_id = enqueue("core.tasks.ping", task_id=falsy_id)
            assert isinstance(returned_id, str)
            assert len(returned_id) > 0
            assert uuid.UUID(returned_id, version=4)


# ==============================================================================
# Category 5: Dispatch Semantics & Eager/Non-Eager Mock Verification
# ==============================================================================


@pytest.mark.django_db(transaction=True)
def test_non_eager_dispatch_invokes_celery_send_task(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Verify that when CELERY_TASK_ALWAYS_EAGER=False, _dispatch invokes
    celery_app.send_task with correct queue, task_name, args, kwargs, and task_id.
    """
    from config.celery import app as celery_app

    mock_send = MagicMock()
    monkeypatch.setattr(celery_app, "send_task", mock_send)
    monkeypatch.setattr(settings, "CELERY_TASK_ALWAYS_EAGER", False)

    with transaction.atomic():
        task_id = enqueue(
            "core.tasks.ping",
            "arg1",
            100,
            queue="ai",
            task_id="custom-non-eager-id",
            extra_kwarg="val",
        )
        assert mock_send.call_count == 0

    # Upon commit:
    assert mock_send.call_count == 1
    mock_send.assert_called_once_with(
        "core.tasks.ping",
        args=("arg1", 100),
        kwargs={"extra_kwarg": "val"},
        queue="ai",
        task_id="custom-non-eager-id",
    )
    assert task_id == "custom-non-eager-id"


@pytest.mark.django_db(transaction=True)
def test_eager_dispatch_with_unregistered_task_path_raises_not_registered() -> None:
    """
    If a task path cannot be imported via import_string or resolved in app.tasks,
    _dispatch must raise NotRegistered upon commit and NOT fall back to app.send_task.
    """
    from celery.exceptions import NotRegistered

    from config.celery import app as celery_app

    mock_send = MagicMock()
    with patch.object(celery_app, "send_task", mock_send):
        with pytest.raises((NotRegistered, ImportError)):
            with transaction.atomic():
                enqueue(
                    "unregistered.bogus.task",
                    queue="gpu",
                    task_id="fallback-id",
                )

        assert mock_send.call_count == 0


@pytest.mark.django_db(transaction=True)
def test_fifo_execution_order_on_transaction_commit() -> None:
    """
    Verify multiple tasks enqueued within a single transaction execute strictly in FIFO order.
    """
    from config.celery import app as celery_app

    execution_order: list[int] = []

    def make_ordered_task(idx: int):
        def _task():
            execution_order.append(idx)

        name = f"core.tasks.fifo_{idx}"
        celery_app.tasks.register(celery_app.task(_task, name=name))
        return name

    task_names = [make_ordered_task(i) for i in range(10)]

    with transaction.atomic():
        for name in task_names:
            enqueue(name)

        assert len(execution_order) == 0

    assert execution_order == list(range(10))


@pytest.mark.django_db(transaction=True)
def test_chained_task_enqueue_during_eager_execution() -> None:
    """
    Verify a task running in eager mode can itself enqueue another task,
    and the chained task executes cleanly.
    """
    from config.celery import app as celery_app

    chain_log: list[str] = []

    def step2():
        chain_log.append("step2")

    def step1():
        chain_log.append("step1")
        enqueue("core.tasks.chain_step2", queue="ai")

    celery_app.tasks.register(celery_app.task(step1, name="core.tasks.chain_step1"))
    celery_app.tasks.register(celery_app.task(step2, name="core.tasks.chain_step2"))

    with transaction.atomic():
        enqueue("core.tasks.chain_step1", queue="cpu")

    assert chain_log == ["step1", "step2"]


@pytest.mark.django_db(transaction=True)
def test_eager_exception_propagation() -> None:
    """
    In eager mode with CELERY_TASK_EAGER_PROPAGATES=True, an unhandled exception
    in the task is propagated when the transaction commits and dispatches.
    """
    from config.celery import app as celery_app

    def failing_task():
        raise ZeroDivisionError("Deliberate task error")

    celery_app.tasks.register(celery_app.task(failing_task, name="core.tasks.deliberate_fail"))

    with pytest.raises(ZeroDivisionError, match="Deliberate task error"):
        with transaction.atomic():
            task_id = enqueue("core.tasks.deliberate_fail")
            assert isinstance(task_id, str)


@pytest.mark.django_db(transaction=True)
def test_complex_data_structures_forwarding() -> None:
    """
    Verify complex nested arguments and keyword arguments (nested dicts, lists, booleans, ints)
    are forwarded faithfully without data loss or corruption.
    """
    from config.celery import app as celery_app

    received_data: list[tuple[Any, Any]] = []

    def complex_task(*args: Any, **kwargs: Any):
        received_data.append((args, kwargs))

    task_name = "core.tasks.complex_data_task"
    celery_app.tasks.register(celery_app.task(complex_task, name=task_name))

    complex_arg = [{"id": 1, "metadata": {"tags": ["dfm", "ai"], "active": True}}]
    complex_kwarg = {"config": {"threshold": 0.95, "flags": [True, False]}, "batch": 42}

    with transaction.atomic():
        enqueue(task_name, complex_arg, queue="gpu", payload=complex_kwarg)

    assert len(received_data) == 1
    args, kwargs = received_data[0]
    assert args == (complex_arg,)
    assert kwargs == {"payload": complex_kwarg}
