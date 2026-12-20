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
