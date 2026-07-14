# Docker Instruction

This guide runs the **FastAPI backend** and **MySQL 8** together using the repository root `docker-compose.yml`. Use it when you want a repeatable stack without installing Python or MySQL on the host.

## Prerequisites

- [Docker Engine](https://docs.docker.com/engine/install/) and Docker Compose V2 (`docker compose` CLI).
- Optional: [Docker Desktop](https://docs.docker.com/desktop/) on macOS or Windows for a bundled Docker + Compose experience.

Work from the **repository root** (`AR-DermX`) so Compose paths resolve correctly.

## What Compose Starts

| Service | Image / build | Purpose |
| ------- | ------------- | ------- |
| `db` | `mysql:8.0` | Application database; data persisted in named volume `ar_dermx_mysql_data`. |
| `api` | Built from `backend/Dockerfile` (`python:3.10-slim`) | Uvicorn serving `main:app` on port `8000` inside the container. |

The API container mounts `./backend` into `/app` and runs Uvicorn with `--reload` for local development edits on the host.

Compose waits for MySQL to pass its health check before starting the API (`depends_on` with `condition: service_healthy`).

## Quick Start

Start database and API in the background:

```bash
cd /path/to/AR-DermX
docker compose up -d --build
```

Expected defaults (override with environment variables or a `.env` file next to `docker-compose.yml`):

- API base URL on the host: `http://localhost:8000` (maps host `${API_PORT:-8000}` → container `8000`).
- MySQL on the host: `localhost:${MYSQL_PORT:-3306}`.

## Environment Variables

Compose reads variables from your shell or from a **`.env` file in the same directory as `docker-compose.yml`** (repository root). Typical entries mirror `backend/.env.example`; inside Compose the database hostname must be **`db`**, not `localhost`.

| Variable | Default in Compose | Notes |
| -------- | ------------------ | ----- |
| `MYSQL_ROOT_PASSWORD` | `ardermx_root` | Root password for MySQL. |
| `MYSQL_DATABASE` | `ar_dermx` | Database created on first startup. |
| `MYSQL_USER` | `ardermx` | Application user. |
| `MYSQL_PASSWORD` | `ardermx_secret` | Must match the password embedded in `DATABASE_URL`. |
| `MYSQL_PORT` | `3306` | Host port published for MySQL. |
| `API_PORT` | `8000` | Host port published for the API. |
| `DATABASE_URL` | `mysql+pymysql://ardermx:ardermx_secret@db:3306/ar_dermx` | SQLAlchemy URL used by the API container. |

If you change `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`, or the DB service name, update `DATABASE_URL` accordingly.

For production or shared machines, set strong secrets explicitly; do not rely on the documented defaults.

## Verify the Stack

After containers are healthy:

```bash
curl -sS http://localhost:8000/api/v1/health
curl -sS http://localhost:8000/api/v1/health/db
```

Expect HTTP `200` JSON responses; `/health/db` returning `503` usually means MySQL is still starting or `DATABASE_URL` does not match the running database.

From the repo root you can also run the scripted checks described in `docs/connectivity-testing.md`:

```bash
python backend/scripts/connectivity_check.py --base-url http://localhost:8000
```

Use `API_PORT` if you mapped the API to a non-default host port:

```bash
python backend/scripts/connectivity_check.py --base-url http://localhost:${API_PORT:-8000}
```

## Everyday Commands

| Goal | Command |
| ---- | ------- |
| View logs (follow) | `docker compose logs -f` |
| Logs for one service | `docker compose logs -f api` or `docker compose logs -f db` |
| Stop containers | `docker compose stop` |
| Stop and remove containers | `docker compose down` |
| Remove containers and MySQL volume (wipes DB data) | `docker compose down -v` |
| Rebuild API image after dependency changes | `docker compose build api && docker compose up -d api` |

## Development Notes

- **Hot reload**: The API service uses `uvicorn ... --reload` and bind-mounts `./backend`. Editing Python files on the host reloads the process inside the container.
- **Requirements**: After changing `backend/requirements.txt`, rebuild the `api` image (`docker compose build api`).
- **Ignored paths**: `backend/.dockerignore` excludes items such as local virtual environments and `.env` files from the image build context; runtime configuration for Compose comes from `environment` / `.env`, not from copying `.env` into the image.

## Docker Compose Reference Files

- Compose definition: `docker-compose.yml`
- API image recipe: `backend/Dockerfile`

For HTTP routes, auth flows, and Postman-oriented checks, see `docs/connectivity-testing.md` and `docs/testing-instruction.md`.
