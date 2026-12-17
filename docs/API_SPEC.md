# API contract — Starter v1

**Base URL** `http://127.0.0.1:8000` (default local run). JSON request/response.

| Method | Path | Request | Success | Typical failure |
|---|---|---|---|---|
| GET | `/health` | none | 200 `{ "status": "ok" }` | — |
| GET | `/tasks` | none | 200 array, ordered by id | — |
| POST | `/tasks` | `{ "title": "Read CI logs" }` | 201 task | 422 invalid title |
| PATCH | `/tasks/{id}` | `{ "status": "done" }` | 200 updated task | 404 unknown id, 422 invalid status |
| DELETE | `/tasks/{id}` | none | 204 empty body | 404 unknown id |

Task JSON: `{"id":1,"title":"Read CI logs","status":"todo"}`.
Valid statuses: `todo`, `in_progress`, `done`. New tasks start with `todo`.
Title: 1–120 characters (Pydantic checks length; whitespace-only strings are currently accepted).
Storage: SQLite default (`data/tasks.db`) or PostgreSQL via `DATABASE_URL`.
SQLite creates its file only after the parent `data/` directory exists.
Tables are created on app startup; this is a teaching starter, **not production migrations**.
`/health` reports API liveness; it does **not** test PostgreSQL connectivity.

**Task for students**: implement at least 4 additional meaningful tests including success, bad input, status update, and error case. Existing smoke tests do not satisfy this requirement by themselves.
