# Connectivity Testing Guide

This project has two health endpoints:

- `GET /api/v1/health` (backend liveness)
- `GET /api/v1/health/db` (backend to MySQL connectivity)

## Recommended validation flow

1. Start services:
   - `docker compose up -d`
2. Run quick automated smoke test:
   - `python backend/connectivity_check.py --base-url http://localhost:8000`
3. Validate in Postman collection runner (under `postman/collections/AR-DermX API`):
   - `Liveness Check`
   - `Database Connectivity Check`

## Expected outcomes

- `health` returns HTTP `200` with JSON containing `status: "ok"`.
- `health/db` returns HTTP `200` with JSON containing:
  - `status: "ok"`
  - `database: "reachable"`

If MySQL is down or `DATABASE_URL` is wrong, `health/db` should fail with HTTP `503`.

## CI-friendly command

Use this command in CI to fail the pipeline on connectivity regressions:

- `python backend/connectivity_check.py --base-url http://localhost:8000`

The script exits with code `0` on success and `1` on failure.
