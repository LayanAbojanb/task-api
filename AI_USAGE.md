# AI usage log

Both students used **Claude (Anthropic)** as a step-by-step assistant. Every command was run by us,
every output was checked by us, and we can explain every line that was submitted.

## Layan Abojanb

| What | How AI helped | How it was verified |
|---|---|---|
| Git / GitHub setup | Explained repo creation, `git init`, remote, Personal Access Token scopes (`repo`, `workflow`) | Push succeeded; checked `git status` before the first commit (no `.env`, `.venv`, `*.db`) |
| API tests (`tests/test_tasks_api.py`) | Proposed tests mapped to `docs/API_SPEC.md` and `app/schemas.py` | Ran `pytest -v` (10 → 11 passed); F1 showed a test really fails when the behavior breaks. The 120-character boundary test came from Baraah's human review, not from AI |
| CI (`ci.yml`) | Drafted the workflow and explained triggers and steps | Green runs on PR #1; red run in F1 |
| Review of PR #2, #5, #6 | Explained the Dockerfile / Compose lines and suggested what to check and comment | Ran the image and the Compose persistence test myself before approving |
| F1, F3 | Step-by-step guidance and root-cause explanation | Observed the real failures (CI log, `docker ps -a`, `docker logs`) and the fixes |
| Documentation | Drafted this file, `evidence/MIDTERM_EVIDENCE.md` and the Git/Review, Testing, CI decision sections from my real links, commits and outputs | Checked every link, SHA and result against GitHub and the terminal output |

## Baraah Daghash

| What | How AI helped | How it was verified |
|---|---|---|
| Dockerfile, `.dockerignore`, CI Docker step | Guidance on layer order, non-root user, build context | Local build/run, `/health` 200, green CI |
| Compose + PostgreSQL + volume | Guidance on healthcheck, `service_healthy`, `$$` escaping, named volume | `docker compose ps` healthy, persistence test (`down` without `-v` → data kept) |
| F2, F4 | Step-by-step guidance and root-cause explanation | Red CI log (F2), `docker compose logs api` (F4), green after fix |
| README, decisions (Dockerfile, Compose, PostgreSQL, Volume) | Drafting help | Commands re-run; README followed in a clean clone |

## What we did not accept blindly
- No test was changed to force a failure (F1 changes application behavior, as required).
- Passwords are not in the repository; `.env` is git-ignored and was checked with `git status` / `git check-ignore`.
- No self-merge: every PR was merged by the partner after green CI (PR #1 without a formal "Approve"; PR #2 onward approved before merge).
