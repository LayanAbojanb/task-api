# Engineering decisions

Each component: **Goal → Choice → Reason → Risk → Verification → Best practice**.

## Dockerfile
- **Goal:** Build a reproducible image that runs the API.
- **Choice:** `python:3.12-slim` (same Python as CI); `COPY requirements.txt` → `RUN pip install --no-cache-dir -r requirements.txt` → `COPY app ./app`; non-root user `appuser`; `CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]`; `.dockerignore`.
- **Reason:** Dependencies change rarely and code changes often, so the install layer stays cached (first build ~115 s, rebuild 0.4 s with all layers `CACHED`). Only runtime dependencies go into the image (no pytest/ruff). `0.0.0.0` lets `-p 8000:8000` reach the server from outside the container. `/app/data` is created because the default SQLite URL (`sqlite:///./data/tasks.db`) needs the folder and SQLite does not create it.
- **Risk:** `RUN pip install` before `COPY requirements.txt` makes the build fail (experiment F2). `COPY . .` before the install would still build, but every code change would reinstall all dependencies (cache anti-pattern, not an F2 failure).
- **Verification:** `docker build` + `docker run -p 8000:8000` → `GET /health` 200, `POST /tasks` 201; CI step `Docker build smoke check` green.
- **Best practice:** small official base image, layer order for cache, `.dockerignore` (no `.env`, `.git`, `.venv`, `*.db` in the build context), non-root user, exec-form `CMD` (uvicorn is PID 1 and receives stop signals).

## Compose
- **Goal:** Run the API and the database together with one command, the same way on every machine.
- **Choice:** `compose.yaml` with services `db` and `api`; `api` is built from the Dockerfile; `depends_on: db: condition: service_healthy`; values come from a local `.env`, documented in `.env.example`.
- **Reason:** Compose creates one shared network with built-in DNS, so services reach each other by name. The API waits until PostgreSQL really accepts connections, not only until its container started.
- **Risk:** A wrong host in `DATABASE_URL` stops the API at startup (experiment F4: `dbx` → `failed to resolve host 'dbx'`, api `Exited (3)`, db still healthy). `localhost` would point to the API container itself.
- **Verification:** `docker compose up -d --build` → db `healthy`, api `Up`; F4 broken → diagnosed with `docker compose ps -a` and `docker compose logs api`; fixed → `/health` 200, `GET`/`POST /tasks` OK.
- **Best practice:** service name as host, healthcheck + `service_healthy`, no secrets in the file, `.env` git-ignored.

## PostgreSQL
- **Goal:** A real database server instead of a local SQLite file.
- **Choice:** Official image `postgres:17`; `DATABASE_URL=postgresql+psycopg://USER:PASSWORD@db:5432/DBNAME`; healthcheck `pg_isready -U $POSTGRES_USER -d $POSTGRES_DB`.
- **Reason:** The application already supports PostgreSQL through `DATABASE_URL` (`app/database.py`), so no code change was needed. The version is pinned because newer images (18+) changed the data directory layout.
- **Risk:** A password with URL special characters (`@ : / #`) breaks the URL; an unpinned `latest` tag can change behavior; `/health` does not prove database access.
- **Verification:** On Compose, `POST /tasks` → 201 and `GET /tasks` returns the task.
- **Best practice:** pinned version, credentials only in `.env` (random hex password), readiness through a healthcheck, verification with a real database operation and not only `/health`.

## Volume
- **Goal:** Data survives removing and recreating the containers.
- **Choice:** Named volume `pgdata` mounted at `/var/lib/postgresql/data`.
- **Reason:** A container's writable layer is deleted with the container. A named volume is managed by Docker and lives independently of the containers.
- **Risk:** `docker compose down -v` deletes the volume and every task.
- **Verification:** `POST` "Persist me" → `docker compose down` (without `-v`) → `docker volume ls` shows `task-api_pgdata` → `docker compose up -d` → `GET /tasks` still returns it. New ids continue the sequence (the next task got id 2).
- **Best practice:** named volume for state, stateless application containers, never `-v` in a persistence test.

## Git / Review
- **Goal:** Every change is reviewed by the partner before it reaches `main`.
- **Choice:** One branch per change (`feature/*`, `docs/*`, `experiment/*`), a PR to `main` with a description (what, why, how to verify), a partner review with a concrete comment, merge only after green CI. No self-approval, no self-merge, no `--force`.
- **Reason:** A second person catches what the author misses, and the PR keeps a record of the discussion. Example: in PR #1 the review found a missing boundary test (exactly 120 characters), which was added in commit `3922567` before the merge.
- **Risk:** Rubber-stamp reviews ("LGTM") add nothing; merging a red PR or one's own PR skips the check; force-push deletes history and evidence.
- **Verification:** PR #1 (author Layan, merged by Baraah), PR #2, #5, #6 (author Baraah, approved and merged by Layan) – each with a review comment and green CI. In PR #1 the review was a comment without the formal "Approve" button; from PR #2 on, every PR was approved before merge. Experiment PRs #3 and #4 were drafts and closed without merge.
- **Best practice:** small focused PRs, review the diff and run it, fix by pushing to the same branch, draft PRs for experiments, protect `main` from direct breaks.

## Testing
- **Goal:** Automatically detect when the API stops meeting `docs/API_SPEC.md`.
- **Choice:** 9 new pytest tests in `tests/test_tasks_api.py` covering the four required types: success (`POST` → 201, status `todo`), bad input (empty title, 121 characters → 422; exactly 120 → 201), status update (`PATCH` → 200 and saved; invalid status → 422), error case (`PATCH`/`DELETE` unknown id → 404; `DELETE` → 204 and removed).
- **Reason:** Each test checks a requirement from the spec, not an implementation detail. Tests also check side effects (the task was not saved / was really updated / was really removed). The `client` fixture in `tests/conftest.py` creates a fresh in-memory SQLite database per test, so tests are independent and never touch `data/tasks.db`.
- **Risk:** Testing only one side of a limit (fixed by the 120-character boundary test); changing a test instead of the code hides bugs.
- **Verification:** `pytest -v` → 11 passed locally and in CI. F1: changing the default status in `app/main.py` made `test_create_task_starts_as_todo` fail (`assert 'done' == 'todo'`).
- **Best practice:** tests derived from the contract, boundary values, isolated test database, one behavior per test, descriptive test names.

## CI
- **Goal:** Run the same checks on a clean machine for every change, before it reaches `main`.
- **Choice:** `.github/workflows/ci.yml` on `pull_request` to `main` and `push` to `main`; one job on `ubuntu-latest`: Checkout → Setup Python 3.12 (pip cache) → install `requirements-dev.txt` → `ruff check .` → `pytest -v` → `docker build` smoke check.
- **Reason:** "Works on my machine" is not enough; CI uses a fresh runner and the same Python version as the Docker image. Fast checks (lint, tests) run first, so failures are reported early. The Docker step proves the image still builds; nothing is published.
- **Risk:** CI only builds the image and does not run it, so a wrong `CMD` stays green (F3). Adding the Docker step before a Dockerfile exists makes CI red. A token without the `workflow` scope cannot push workflow files.
- **Verification:** green runs on PR #1 and later PRs; red → green in F1 (tests) and F2 (Docker build).
- **Best practice:** run on every PR, pin the language version, cache dependencies, fail fast, keep the run URL as evidence.
