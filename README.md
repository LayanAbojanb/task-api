# Task API – DevOps midterm: From Code to Green CI

A small FastAPI + SQLAlchemy task-management API, wrapped with the DevOps workflow of the midterm:
Git branches and Pull Requests with mutual review, tests and lint, GitHub Actions CI,
a Dockerfile, and Docker Compose with PostgreSQL and a named volume.

**Team:** Layan Abojanb (`214246332`) · Baraah Daghash (`213504970`)

| Document | What is in it |
|---|---|
| `docs/API_SPEC.md` | API contract (endpoints, status codes, validation) |
| `docs/ENGINEERING_DECISIONS.md` | Goal → Choice → Reason → Risk → Verification → Best practice per component |
| `evidence/MIDTERM_EVIDENCE.md` | Evidence E1–E6, failure experiments F1–F4, division of responsibility |
| `AI_USAGE.md` | How AI tools were used and how their output was verified |

## Project structure

```text
app/                      FastAPI application (main.py, database.py, models.py, schemas.py, seed.py)
tests/                    pytest tests (conftest.py uses an in-memory SQLite DB)
docs/                     API spec and engineering decisions
evidence/                 evidence log and screenshots
.github/workflows/ci.yml  CI: install → lint → tests → Docker build
Dockerfile                image of the API
.dockerignore             files kept out of the Docker build context
compose.yaml              api + db (PostgreSQL) with healthcheck and named volume
.env.example              variables for Compose (copy to .env)
```

## Prerequisites

- Windows with **WSL2 + Ubuntu**, or Linux. Run every command in the Ubuntu terminal, from the project root.
- **Git**
- **Python 3.11+** (we use 3.12, the same version as CI and the Docker image)
- **Docker** with **Docker Compose v2** (`docker compose version`)
- **curl**
- **openssl** (used to generate a random database password)

Check:

```bash
git --version
python3 --version
docker --version
docker compose version
```

## 1. Clone

The repository is public; anyone can clone it.

```bash
git clone https://github.com/LayanAbojanb/task-api.git
cd task-api
```

## 2. Run locally (SQLite)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs and http://127.0.0.1:8000/health.
Without `DATABASE_URL` the API uses SQLite at `data/tasks.db` (git-ignored). Stop with `Ctrl+C`.

Optional seed data (second terminal, venv active): `python -m app.seed`

## 3. Tests and lint

```bash
source .venv/bin/activate
python -m pytest -v
python -m ruff check .
```

Expected: `11 passed` and `All checks passed!`.
The `client` fixture in `tests/conftest.py` creates a fresh in-memory SQLite database for every test,
so tests are independent and never write to `data/tasks.db`.
Ruff settings are in `pyproject.toml` (line length 100, rules E4, E7, E9, F).

## 4. CI (GitHub Actions)

`.github/workflows/ci.yml` runs on every **pull request to `main`** and every **push to `main`**:

1. Checkout
2. Setup Python 3.12 (pip cache)
3. Install `requirements-dev.txt`
4. Lint: `ruff check .`
5. Tests: `pytest -v`
6. Docker build smoke check: `docker build -t task-api:ci .` (build only, nothing is published)

Results: the **Actions** tab, or the checks section at the bottom of each PR.
A branch without a PR does not trigger CI.

## 5. Docker: build and run

```bash
docker build -t task-api:local .
docker run --rm -p 8000:8000 task-api:local
```

In a second terminal:

```bash
curl -i http://127.0.0.1:8000/health
curl -i -X POST http://127.0.0.1:8000/tasks -H 'Content-Type: application/json' -d '{"title":"From Docker"}'
```

Expected: `200 {"status":"ok"}` and `201 Created`. Stop with `Ctrl+C`.
Here the API uses SQLite **inside the container**: the data is deleted together with the container.
For persistent data use Compose (next section).

## 6. Docker Compose: API + PostgreSQL

### 6.1 Create `.env` (once)

```bash
cp .env.example .env
sed -i "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(openssl rand -hex 12)/" .env
git check-ignore -v .env
```

`.env` holds the real password and is git-ignored (`git check-ignore` must print a `.gitignore` line).
Use only letters and digits in the password: it becomes part of `DATABASE_URL`.

### 6.2 Start and check

```bash
docker compose up -d --build
docker compose ps
```

Expected: `db` is `Up ... (healthy)` and `api` is `Up`. The api starts only after the db
healthcheck (`pg_isready`) passes (`depends_on: condition: service_healthy`).

```bash
curl -i -X POST http://127.0.0.1:8000/tasks -H 'Content-Type: application/json' -d '{"title":"Persist me"}'
curl -i http://127.0.0.1:8000/tasks
docker compose logs api
```

Inside Compose the API connects to `db:5432`: `db` is the service name, resolved by the Compose network DNS.

### 6.3 Persistence test

```bash
docker compose down          # WITHOUT -v
docker volume ls --filter name=task-api
docker compose up -d
curl -i http://127.0.0.1:8000/tasks    # "Persist me" is still there
```

The data lives in the named volume `task-api_pgdata`, mounted at `/var/lib/postgresql/data`.

### 6.4 Stop / full reset

```bash
docker compose down        # stop, keep data
docker compose down -v     # ⚠️ also deletes the volume = all tasks
```

## 7. API examples

```bash
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/tasks
curl -i -X POST http://127.0.0.1:8000/tasks -H 'Content-Type: application/json' -d '{"title":"Review PR"}'
curl -i -X PATCH http://127.0.0.1:8000/tasks/1 -H 'Content-Type: application/json' -d '{"status":"done"}'
curl -i -X DELETE http://127.0.0.1:8000/tasks/1
```

Valid statuses: `todo`, `in_progress`, `done`. Title: 1–120 characters. Unknown id → `404`. Invalid input → `422`.
`/health` does **not** check the database; use `GET /tasks` to check DB access.

## 8. Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| `ModuleNotFoundError` | venv not active / deps missing / wrong folder | `source .venv/bin/activate`, `pip install -r requirements-dev.txt`, run from project root |
| `address already in use` on port 8000 | local uvicorn, an old container or Compose already uses it | `Ctrl+C`, `docker ps`, `docker compose down`, or use another port |
| Container exits right after `docker run` | wrong module/command in `CMD`, startup error | `docker ps -a` (status `Exited`), `docker logs <container>` |
| Container runs but no response from host | server listens on `127.0.0.1` or port mismatch | `CMD` must use `--host 0.0.0.0`; `-p 8000:8000` must match `--port` |
| `Could not open requirements file` in build | `RUN pip install` before `COPY requirements.txt` | copy `requirements.txt` first, then install |
| Compose: api `Exited`, `failed to resolve host` / `connection refused` | wrong host in `DATABASE_URL` (`localhost` or a typo) | host must be `db`; check `docker compose logs api` |
| Compose: `The "POSTGRES_..." variable is not set` | `.env` missing | `cp .env.example .env` and set a password |
| Tasks disappeared after restart | `docker compose down -v`, or no named volume | use `down` without `-v` |
| `/health` 200 but `/tasks` fails | DB problem (`/health` does not use the DB) | `docker compose ps`, `docker compose logs db api` |
| CI did not run on my branch | CI runs only on PR to `main` / push to `main` | open a PR |
| `git push` rejected for `.github/workflows/ci.yml` | token without `workflow` scope | create a token with `repo` + `workflow` |
| `permission denied ... docker.sock` | user not allowed to use Docker | enable Docker Desktop WSL integration, or add the user to the `docker` group and reopen the terminal |

## 9. Reproduce from a clean clone

Checked in a new folder, following only this README:

```bash
cd /tmp && rm -rf task-api-clean
git clone https://github.com/LayanAbojanb/task-api.git task-api-clean
cd task-api-clean
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -v && python -m ruff check .
docker build -t task-api:local .
cp .env.example .env
sed -i "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(openssl rand -hex 12)/" .env
docker compose up -d --build && docker compose ps
```

Then run the persistence test from section 6.3.
If the original project's Compose is still running, stop it first (`docker compose down` in that folder): both use port 8000.

## Rules we follow

- Work in branches and Pull Requests; no self-approval and no self-merge.
- Intentional failures only in `experiment/*` branches, never merged into `main`.
- No `git push --force`; no secrets in the repository (`.env` is git-ignored).
- Stable submission point: tag `midterm-v2`.
