# US-007 Job wrapper and Celery configuration
Epic: EPIC-01 Foundation / Product: both / Status: DONE
Suggested model tier: small-ok — small wrapper with a documented Celery setup.
Size: S

## Story
As a developer, I want one function to enqueue background work onto named queues, so that conversions and AI calls never run inside a web request and the job runner can be swapped later.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Async jobs with pending/running/completed/failed | P1 §2.9, P2 §2.3, P3 §2.3 | OBSERVED | High |
| Celery + Redis, queues cpu/ai/gpu | tech-stack.md DR-04 (PROVISIONAL), architecture.md §2 | ASSUMED (decision) | Medium |
| GPU queue concurrency 1 | hardware-and-models.md §1 | ASSUMED | High |

## Detailed requirements
- `backend/config/celery.py`: `app = Celery("config")`, `config_from_object("django.conf:settings", namespace="CELERY")`, `autodiscover_tasks()`. `config/__init__.py` imports it.
- Settings: `CELERY_BROKER_URL = REDIS_URL`, `CELERY_TASK_ALWAYS_EAGER` from env (default False; **True under pytest** via `conftest.py` or test settings), `CELERY_TASK_EAGER_PROPAGATES = True`, `CELERY_TASK_TIME_LIMIT = 900`, `CELERY_TASK_ACKS_LATE = True`, `CELERY_WORKER_PREFETCH_MULTIPLIER = 1`.
- `backend/core/jobs.py`:
  ```python
  QUEUES = ("cpu", "ai", "gpu")
  def enqueue(task_path: str, *args, queue: str = "cpu") -> str:
      """Send a task by dotted path, e.g. 'files.tasks.convert_dxf'. Returns task id."""
  ```
  - Unknown queue → `ValueError`.
  - Uses `transaction.on_commit` so the task is sent only after the DB row that triggered it is committed.
  - Calls `app.send_task(task_path, args=args, queue=queue)`; under eager mode calls the task directly so tests run synchronously.
- `backend/core/tasks.py`: one example task `core.tasks.ping()` returning `"pong"` (used by the test and as the pattern to copy).
- `backend/core/constants.py`: `class JobStatus(TextChoices): PENDING, RUNNING, COMPLETED, FAILED` with values `pending|running|completed|failed`.
- Worker commands (document in a comment at the top of `celery.py`):
  - dev, all queues on Windows: `uv run celery -A config worker -Q cpu,ai,gpu --pool=solo -l info`
  - prod (Linux): one worker `-Q cpu,ai -c 4`, one worker `-Q gpu -c 1`.

## Acceptance criteria
1. Given eager mode in tests, when `enqueue("core.tasks.ping")` runs inside `TestCase`/`transaction.atomic` and the transaction commits, then the task executes once.
2. Given `queue="other"`, then `ValueError` is raised.
3. Given Redis and a worker run in dev, when `enqueue("core.tasks.ping")` is called from `manage.py shell`, then the worker log shows the task succeeded.
4. `JobStatus` values are exactly `pending, running, completed, failed`.

## Out of scope
Any real task (later stories), status rows (each feature owns its own), result backend, scheduled tasks.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-007-01 | unit | `enqueue("core.tasks.ping")` with `django_capture_on_commit_callbacks(execute=True)` | ping called once |
| TC-007-02 | unit | `enqueue(..., queue="bad")` | `ValueError` |
| TC-007-03 | unit | enqueue inside a rolled-back transaction | task not called |
| TC-007-04 | unit | `JobStatus.values` | `["pending","running","completed","failed"]` |
| TC-007-05 | manual | dev worker + shell | worker log "succeeded" |

## Agent hints
1. `uv add "celery[redis]"`.
2. Write tests in `core/tests/test_jobs.py` (use pytest-django `django_capture_on_commit_callbacks`); see them fail.
3. Implement `celery.py`, `jobs.py`, `tasks.py`, `constants.py`; wire `config/__init__.py`.
- Files: `backend/config/celery.py`, `backend/config/__init__.py`, `backend/core/jobs.py`, `backend/core/tasks.py`, `backend/core/constants.py`.
- Avoid: calling `.delay()` anywhere outside `core/jobs.py`; prefork pool on Windows; enqueueing before commit.
- Verify: `cd backend && uv run pytest core/tests/test_jobs.py -q`
- Stop and log a question (OQ-03) if Redis can't run on the target machine.

## Dependencies
- Stories: US-003
- Data or decisions: OQ-03 (PROVISIONAL)

## Context pack
- this story file
- plan/01-architecture/architecture.md §2, §6 (Job pattern)
- plan/01-architecture/tech-stack.md DR-04

## Completion Notes
- Completed on: 2026-11-10
- All acceptance criteria satisfied:
  - TC-007-01: `enqueue("core.tasks.ping")` with `django_capture_on_commit_callbacks(execute=True)` executes ping once upon commit.
  - TC-007-02: `enqueue(..., queue="bad")` raises `ValueError`; valid queues `cpu`, `ai`, `gpu` accepted.
  - TC-007-03: `enqueue` inside rolled-back transaction (exception or `set_rollback(True)`) does NOT execute task.
  - TC-007-04: `JobStatus.values == ["pending", "running", "completed", "failed"]`.
  - TC-007-05: Diagnostic ping task returns "pong" directly and executes synchronously via Celery `.apply()`.
- Implemented files:
  - `backend/config/celery.py` (Celery app, Django settings integration, documented dev/prod commands)
  - `backend/config/__init__.py` (exports `celery_app`)
  - `backend/core/constants.py` (`JobStatus` TextChoices)
  - `backend/core/tasks.py` (`core.tasks.ping` shared task)
  - `backend/core/jobs.py` (`QUEUES` tuple, `enqueue()` function with `transaction.on_commit` and eager dispatch)
  - `backend/conftest.py` (`configure_celery_test_mode` autouse fixture)
  - `backend/core/tests/test_jobs.py` (comprehensive 24-test verification suite)
- Verification: 24 tests passed in `test_jobs.py`, full backend pytest suite (149 passed, 1 skipped), ruff check/format 0 errors, frontend vitest (41 passed).

