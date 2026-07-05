# AGENTS.md

## Cursor Cloud specific instructions

AR-DermX has three surfaces: `backend` (FastAPI + MySQL + TensorFlow), `frontend-web`
(React/Vite), and `mobile-ios` (Unity + Swift). The iOS/Unity client requires macOS +
Xcode and **cannot be built or run on the Linux cloud VM** — treat it as out of scope
here. Cloud dev work targets the backend and the web frontend.

Standard commands live in `README.md`, `backend/README.md`, and `frontend-web/README.md`.
Notes below are only the non-obvious cloud caveats.

### Services

- Backend API (`backend/`): `cd backend && uvicorn main:app --host 0.0.0.0 --port 8000 --reload`.
  Base URL `http://localhost:8000/api/v1`.
- Web (`frontend-web/`): `cd frontend-web && npm run dev` (Vite on port 5173, `host: true`).
- MySQL 8 is a **required** dependency for backend startup (no SQLite fallback). It is
  installed in the VM snapshot but is **not auto-started**. Start it each session with
  `sudo service mysql start` before running the backend, then confirm with
  `sudo mysqladmin ping`. The `ar_dermx` database and `ardermx`/`ardermx_secret` user
  already exist in the snapshot; the app connects over TCP (`127.0.0.1:3306`), not the
  unix socket (the socket is root-only for non-`sudo` clients).

### Startup caveats

- The backend seeds a default sysadmin on first startup: user id `sysadmin`, password `123`
  (see `backend/app/db/init_db.py`). Tables are auto-created via SQLAlchemy `create_all` —
  there are no Alembic migration versions to run.
- ML weights (`backend/models/run004.weights.h5`) are **not committed** and are absent by
  default. The API still starts fine — auth/health/register/login all work; only
  `/scans/verify` inference is disabled (`model_ready: false`). TensorFlow warm-up runs in a
  background thread at startup; set `PRELOAD_SCAN_MODEL_AT_STARTUP=false` in `backend/.env`
  to skip it. To enable inference, place the weights file and set `H5_WEIGHTS_FILE`.
- `.env` files are optional: `backend/app/core/config.py` and the web `defaultApiBaseUrl()`
  already default to the local MySQL URL and `http://localhost:8000`. Copy
  `backend/.env.example`→`backend/.env` and `frontend-web/.env.example`→`frontend-web/.env`
  only when overriding defaults.

### Testing

- Backend has no pytest suite; verification is via HTTP/DB smoke scripts (run with the venv
  Python while the API is up): `python backend/connectivity_check.py --base-url http://localhost:8000`,
  and from `backend/`: `python bootstrap_smoke_test.py --base-url http://localhost:8000`
  and `python auth_smoke_test.py --base-url http://localhost:8000`.
- `frontend-web` build is `npm run build`. **`npm run lint` currently fails**: the `lint`
  script calls `eslint .` but ESLint is neither declared in `devDependencies` nor configured
  — this is a pre-existing repo gap, not an environment issue.
