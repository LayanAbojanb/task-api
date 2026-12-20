# Midterm evidence

**Repository:** https://github.com/LayanAbojanb/task-api
**Team:** Layan Abojanb (`LayanAbojanb`) · Baraah Daghash (`baraahdaghash`)
**Screenshots:** `evidence/screenshots/`

## Summary

| Evidence | Link / screenshot | Date | Student | What does it prove? |
|---|---|---|---|---|
| E1 PR + review | PR #1, #2, #5, #6, #7 · `E1_*.png` | 2026-12-17 – 2026-12-20 | Layan + Baraah | Different authors, real review comments, fix commits after review, partner merged after green CI (exceptions recorded under "Process notes") |
| E2 Local tests | `E2_pytest_ruff_local_layan.png`, `E2_pytest_ruff_local_baraah.png` | 2026-12-17 – 2026-12-20 | Layan + Baraah | pytest and ruff pass locally, project path visible |
| E3 Failed CI | F1 run 50625816562 · F2 run 50626187956 | 2026-12-20 | Layan (F1), Baraah (F2) | CI catches a broken API requirement and a broken Docker build |
| E4 Fixed green CI | F1 run 50626137549 · F2 run 50626836533 | 2026-12-20 | Layan (F1), Baraah (F2) | A fix commit turns CI green again |
| E5 Docker build + health | `E5_*.png` | 2026-12-20 | Baraah (Dockerfile, build/run); Layan (PR #2 review with `whoami`; F3) | Image builds and runs, `/health` 200, non-root user; F3 diagnosed and fixed |
| E6 Compose API + PostgreSQL | `E6_*.png` | 2026-12-20 | Baraah (Compose, persistence, F4); Layan (reproduced in PR #5 review) | db healthy, API on PostgreSQL, data survives `down`/`up`; F4 diagnosed and fixed |
| Stage 8 Clean clone | `S8_clean_clone_persistence.png` | 2026-12-20 | Baraah | The project runs from a fresh clone using only the README |

---

## E1 – Pull requests and review

Overview: `E1_all_pull_requests.png` (all PRs with authors and status), `E1_git_log_graph.png` (branch and merge history).

### PR #1 – API tests + CI (Author: Layan · Reviewer/Merger: Baraah)
- **Date:** opened 2026-12-17, merged 2026-12-20
- **Link:** https://github.com/LayanAbojanb/task-api/pull/1 · CI: https://github.com/LayanAbojanb/task-api/actions/runs/50165681509
- **Result:** Baraah ran the branch locally (10 passed, ruff clean) and left a review comment on line 27 (`test_create_task_rejects_title_over_120_chars`): no test checks that exactly 120 characters is accepted.
- **Cause:** only the invalid side of the boundary was tested; if `max_length` changed to 119 by mistake, no test would fail.
- **Fix:** commit `3922567` adds `test_create_task_accepts_title_of_exactly_120_chars` (201); the conversation was resolved.
- **Verification:** 11 passed locally, CI green; Baraah merged after green CI (merge commit `8905aa0`).
- **Note:** the review was submitted as a comment; the formal "Approve" button was not clicked before this merge (see "Process notes").
- **Screenshots:** `E1_PR1_review_comment.png`, `E1_PR1_merged_by_baraah.png`

### PR #2 – Dockerfile + Docker build in CI (Author: Baraah · Reviewer/Merger: Layan)
- **Date:** 2026-12-20
- **Link:** https://github.com/LayanAbojanb/task-api/pull/2
- **Result:** Layan built and ran the image locally: `/health` 200, `POST /tasks` 201, `docker exec ... whoami` → `appuser`. Review comment on the `chown appuser /app/data` line (SQLite can write without root; data lives inside the container until Compose + volume).
- **Verification:** Approved after green CI (including `Docker build smoke check`); Layan merged (merge commit `9ce4002`).
- **Screenshots:** `E1_PR2_review_by_layan.png`, `E1_PR2_approved_merged_by_layan.png`, `E5_PR2_ci_green_docker.png`

### PR #5 – Compose + PostgreSQL (Author: Baraah · Reviewer/Merger: Layan)
- **Date:** 2026-12-20
- **Link:** https://github.com/LayanAbojanb/task-api/pull/5
- **Result:** Layan ran the persistence test (see E6) and commented: `.env.example` says "letters/digits only" but the placeholder password `change-me` contains a hyphen.
- **Fix:** commit `59822bc` – alphanumeric placeholder password.
- **Verification:** Approved, CI green; Layan merged (merge commit `7db62fb`).
- **Screenshots:** `E1_PR5_review_comment_approved.png`, `E1_PR5_review_fix_merged.png`, `E6_PR_compose_ci_green.png`

### PR #6 – README + engineering decisions (Author: Baraah · Reviewer/Merger: Layan)
- **Date:** 2026-12-20 · **Link:** https://github.com/LayanAbojanb/task-api/pull/6
- **Result:** Layan reviewed the README against the commands that were actually run. Missing decision sections (Git/Review, Testing, CI) were added in a follow-up PR by Layan.
- **Verification:** Approved, CI green; Layan merged (merge commit `019227a`).

### PR #7 – evidence log, AI usage, Git/Review + Testing + CI decisions (Author: Layan · Reviewer/Merger: Baraah)
- **Date:** 2026-12-20 · **Link:** https://github.com/LayanAbojanb/task-api/pull/7
- **Result:** Baraah reviewed the evidence (including her own F2/F4 details) and the AI usage text.
- **Verification:** reviewed and merged by Baraah.

### Process notes (honest record)
- **PR #1:** review comment on line 27 → fix commit `3922567` → merged by Baraah after green CI. The formal "Approve" was not clicked before merge. PR #2, #5 and #6 were approved before merge.
- **Commit `9a4d8fd` (`AI_USAGE.md`):** committed directly to `main` via the GitHub web editor by mistake, instead of to the PR branch. Its content was reviewed by Baraah in PR #7. All other changes to `main` went through PRs.

---

## E2 – Local tests and lint
- **Date / Student:** 2026-12-17 / Layan; Baraah repeated it on her machine while reviewing PR #1
- **Command:** `python -m pytest -v` and `python -m ruff check .` from the project root (WSL, venv active)
- **Result:** `10 passed` (2 smoke + 8 new tests; 11 after the review fix), `All checks passed!`
- **Cause / Fix:** no failure
- **Verification:** the same commands pass in CI (PR #1 run)
- **Screenshots:** `E2_pytest_ruff_local_layan.png`, `E2_pytest_ruff_local_baraah.png`

---

## E3 + E4 – F1: failing API test in CI
- **Date / Student:** 2026-12-20 / Layan
- **Link:** PR #3 (draft, closed without merge) https://github.com/LayanAbojanb/task-api/pull/3 · branch `experiment/f1-test-failure`
- **Break:** commit `5115d26` – in `app/main.py` (`create_task`) the default status changed from `"todo"` to `"done"`. The test was not changed.
- **Result (red):** https://github.com/LayanAbojanb/task-api/actions/runs/50625816562 – `test_create_task_starts_as_todo` failed: `AssertionError: assert 'done' == 'todo'` (also `1 failed` locally).
- **Root cause:** application behavior violates `docs/API_SPEC.md` ("New tasks start with `todo`").
- **Fix:** commit `b29f8bb` restores `"todo"`.
- **Verification (green):** https://github.com/LayanAbojanb/task-api/actions/runs/50626137549 – all tests pass.
- **Screenshots:** `E3_F1_red_ci.png`, `E4_F1_green_ci.png`

## E3 + E4 – F2: failing Docker build in CI
- **Date / Student:** 2026-12-20 / Baraah
- **Link:** PR #4 (draft, closed without merge) https://github.com/LayanAbojanb/task-api/pull/4 · branch `experiment/f2-docker-build`
- **Break:** commit `cc06e76` – `RUN pip install -r requirements.txt` moved before `COPY requirements.txt .`
- **Result (red):** https://github.com/LayanAbojanb/task-api/actions/runs/50626187956 – step `Docker build smoke check` failed: `ERROR: Could not open requirements file: [Errno 2] No such file or directory: 'requirements.txt'` (Dockerfile:12).
- **Root cause:** each Dockerfile instruction sees only files already copied into the image; at that step `requirements.txt` was not in the image yet.
- **Fix:** commit `40b6081` restores `COPY requirements.txt` → `RUN pip install` (also keeps the dependency layer cached).
- **Verification (green):** https://github.com/LayanAbojanb/task-api/actions/runs/50626836533
- **Note:** `COPY . .` before the install is *not* an F2 failure – it builds, it only breaks the cache (anti-pattern).
- **Screenshots:** `E3_F2_local_build_failed.png`, `E3_F2_red_ci.png`, `E4_F2_green_ci.png`

---

## E5 – Docker build, run and health (+ F3)
- **Date / Student:** 2026-12-20 / Baraah (Dockerfile, build and run); Layan verified it in the PR #2 review (including `whoami`) and ran F3
- **Commands:** `docker build -t task-api:local .` · `docker run --rm -p 8000:8000 task-api:local` · `curl -i http://127.0.0.1:8000/health` · `curl -i -X POST http://127.0.0.1:8000/tasks -H 'Content-Type: application/json' -d '{"title":"From Docker"}'`; in the PR #2 review Layan also ran `docker exec task-api-test whoami`
- **Result:** build finished, container `Up`, `/health` → `200 {"status":"ok"}`, `POST /tasks` → `201`; in Layan's review `whoami` → `appuser` (non-root).
- **Cause / Fix:** no failure (the failure case is F3 below)
- **Verification:** CI step `Docker build smoke check` green on PR #2
- **Screenshots:** `E5_docker_build_run_health.png`, `E5_PR2_ci_green_docker.png` (CI step `Docker build smoke check`)

### F3 – container fails at runtime (local only)
- **Break:** branch `experiment/f3-runtime` (local, no commit): `CMD` module changed from `app.main:app` to `app.mainx:app`.
- **Result:** `docker build` succeeded (0.9 s, cached layers); `docker ps -a` → `Exited (3)`; `docker logs task-api-f3` → `ERROR: Error loading ASGI app. Could not import module "app.mainx".`; `curl` → `Failed to connect`.
- **Root cause:** `CMD` is only stored at build time and executed at `docker run`; CI only builds the image, so CI stays green while the container cannot start.
- **Fix:** `git restore Dockerfile`, rebuild, run.
- **Verification:** container `Up`, `GET /health` → 200.
- **Screenshots:** `E5_F3_container_exited.png`, `E5_F3_fixed.png`
- F3 was not run in GitHub Actions; no workflow checks it.

---

## E6 – Compose: API + PostgreSQL + persistence (+ F4)
- **Date / Student:** 2026-12-20 / Baraah (Compose, persistence test, F4); Layan reproduced the persistence test while reviewing PR #5
- **Commands:**
  ```
  cp .env.example .env              # local password, git-ignored
  docker compose up -d --build
  docker compose ps                 # db Up (healthy), api Up
  curl -X POST .../tasks -d '{"title":"Persist me"}'   # 201
  docker compose down               # WITHOUT -v
  docker compose up -d
  curl .../tasks                    # [{"id":1,"title":"Persist me","status":"todo"}]
  docker volume ls --filter name=task-api
  ```
- **Result:** api started only after db was healthy; the task survived removing and recreating the containers; volume `task-api_pgdata` exists (Compose names it `<project folder>_pgdata`; in Layan's local folder it was `task-api-starter_pgdata`).
- **Cause / Fix:** no failure (the failure case is F4 below)
- **Verification:** `GET /tasks` after `down`/`up` still returns "Persist me"; `.env` is not tracked by Git
- **Screenshots:** `E6_compose_up_post_get.png`, `E6_persistence_after_down_up.png`, `E6_env_not_tracked.png` (`.env` is not tracked by Git), `E6_PR_compose_ci_green.png`

### F4 – Compose cannot reach the DB (local only)
- **Break:** host in `DATABASE_URL` changed from `db` to `dbx`.
- **Result:** `docker compose ps -a` → db `healthy`, api `Exited (3)`; `docker compose logs api` → `failed to resolve host 'dbx'`.
- **Root cause:** inside the Compose network, services are reached by their service name (Compose DNS); `dbx` does not exist. `localhost` would also fail, because inside the api container it points to the api container itself.
- **Fix:** host restored to `db`, `docker compose up -d`.
- **Verification:** `/health` 200, `POST`/`GET /tasks` work.
- **Screenshots:** `E6_F4_api_cannot_resolve_db.png`, `E6_F4_api_exited_logs.png`, `E6_F4_fixed.png`
- F4 was not run in GitHub Actions.

---

## Stage 8 – Reproduce from a clean clone
- **Date / Student:** 2026-12-20 / Baraah
- **Command:** `git clone https://github.com/LayanAbojanb/task-api.git /tmp/task-api-clean`, then only the steps in `README.md` (venv, tests, lint, Docker build, `.env`, Compose, persistence test)
- **Result:** `11 passed`, ruff `All checks passed!`, `docker build` OK, Compose: db `healthy` and api `Up`; after `docker compose down` (without `-v`) and `up -d` the task was still there (volume `task-api-clean_pgdata`).
- **Cause / Fix:** no failure; no README fixes were needed.
- **Verification:** the clone was set up using only the README, without any other files or instructions.
- **Screenshot:** `S8_clean_clone_persistence.png`

---

## Division of responsibility

| Student | Branch / PR | Main contribution | Partner's component I can explain |
|---|---|---|---|
| Layan Abojanb | `feature/api-tests` (PR #1), `experiment/f1-test-failure` (PR #3), `experiment/f3-runtime` (local), `docs/evidence-screenshots` (PR #7) | Repository setup, 9 API tests, CI workflow (lint + tests), F1, F3, evidence log, AI usage, decisions for Git/Review, Testing, CI; reviewed and merged PR #2, #5, #6 | Dockerfile (layer order, non-root user, `0.0.0.0`), Compose (healthcheck, `service_healthy`, `db` host, named volume) |
| Baraah Daghash | `feature/dockerfile` (PR #2), `experiment/f2-docker-build` (PR #4), `feature/compose-postgres` (PR #5), `docs/readme-and-decisions` (PR #6) | Dockerfile + `.dockerignore`, Docker build step in CI, F2, Compose + PostgreSQL + volume, F4, README, decisions for Dockerfile, Compose, PostgreSQL, Volume; reviewed and merged PR #1 and PR #7 | API tests (four test types, boundary test, isolated test DB), CI triggers and steps |
