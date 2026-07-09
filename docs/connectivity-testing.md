# Connectivity & Auth Testing Guide

The API exposes the following routes under `/api/v1`:

| Method | Path             | Auth                | Purpose                                                    |
| ------ | ---------------- | ------------------- | ---------------------------------------------------------- |
| GET    | `/health`        | Public              | Backend liveness — `{"status":"ok",...}`                   |
| GET    | `/health/db`     | Public              | DB connectivity — `SELECT 1`; **503** if down              |
| POST   | `/auth/login`    | Public              | Login by `user_id` + `password`; returns JWT               |
| GET    | `/auth/me`       | Bearer JWT          | Current user + profile fields; **401** when token missing/invalid |
| PATCH  | `/me/profile`    | Bearer JWT          | Update optional profile fields (`display_name`, `age`, `sex`, `phone`, `city`) |
| GET    | `/admin/stats`   | Bearer JWT (sysadmin) | Overview totals + scans-per-disease series for the chart |

> `POST /auth/login` now takes `{"user_id": "...", "password": "..."}`. Email-based login has been removed.

## Recommended validation flow

1. Start MySQL (from repo root), then start the API from `backend` (so startup `init_db` runs):
   - `docker compose up -d db`
   - `cd backend && uvicorn main:app --reload`
2. Smoke-test health + DB (HTTP only):
   - `python backend/connectivity_check.py --base-url http://localhost:8000`
3. Verify the default **sysadmin** row exists (direct DB query):
   - `cd backend && python bootstrap_smoke_test.py --base-url http://localhost:8000`
   - HTTP-only: `cd backend && python bootstrap_smoke_test.py --base-url http://localhost:8000 --skip-db-user`
4. Test the auth router end-to-end (HTTP only):
   - `cd backend && python auth_smoke_test.py --base-url http://localhost:8000`
   - Flags: `--user-id sysadmin`, `--password 123`, `--expected-email example@email.com` (defaults shown).
   - Runs four checks:
     1. `POST /auth/login` with valid `user_id`+`password` → `200`, issues JWT, `is_sysadmin=true`.
     2. `GET /auth/me` with the JWT → `200`, matches `user_id` and `expected_email`.
     3. `GET /auth/me` without token → `401`.
     4. `POST /auth/login` with wrong password → `401`.
5. Validate in Postman (collection `postman/collections/AR-DermX API`):
   - Confirm collection variables: `baseUrl=http://localhost:8000`, `sysadminUserId=sysadmin`, `sysadminPassword=123`, `authToken` empty.
   - Run in this order:
     1. **Liveness Check** → `200` with `"status":"ok"`.
     2. **Database Connectivity Check** → `200` with `"status":"ok"` and `"database":"reachable"`.
     3. **Auth — Login (sysadmin, by user_id)** → `200`; tests assert password verification (JWT issued), `user_id` echoed, `is_sysadmin=true`, and store `authToken`.
     4. **Auth — Login (wrong password) should 401** → `401`.
     5. **Auth — Login (unknown user_id) should 401** → `401`.
     6. **Admin — Dashboard Stats** → `200`, returns `overview` and `scans_per_disease`.

## Postman validation: `user_id` drives password verification

The `Auth — Login (sysadmin, by user_id)` request uses these collection variables so the tests validate that the **password matches the given user_id**:

- Request body:
  ```json
  {
    "user_id": "{{sysadminUserId}}",
    "password": "{{sysadminPassword}}"
  }
  ```
- Tests (excerpt):
  ```js
  pm.test("password verified (access_token issued)", () => {
    pm.expect(data.access_token).to.be.a("string").and.not.empty;
  });
  pm.test("user_id echoed matches request", () => {
    pm.expect(data.user_id).to.eql(pm.collectionVariables.get("sysadminUserId"));
  });
  pm.test("is_sysadmin is true", () => {
    pm.expect(data.is_sysadmin).to.eql(true);
  });
  ```
- Negative requests (`auth-login-invalid.*`, `auth-login-unknown-user.*`) assert `401` when either the password is wrong or the `user_id` does not exist.

## Expected outcomes

- `GET /health` → `200` with `status=ok`.
- `GET /health/db` → `200` with `status=ok`, `database=reachable`. `503` means MySQL is down or `DATABASE_URL` is wrong.
- `POST /auth/login` (valid) → `200`, body: `access_token`, `token_type=bearer`, `user_id`, `is_sysadmin`.
- `POST /auth/login` (wrong password or unknown user_id) → `401` with `detail="Invalid user ID or password"`.
- `GET /auth/me` with `Authorization: Bearer <token>` → `200` with `{id, email, is_sysadmin, display_name, age, sex, phone, city}` (profile fields may be `null`).
- `PATCH /me/profile` with valid JWT → `200`, returns updated `MeResponse`; send `null` to clear optional fields.
- `GET /auth/me` without a token → `401` with `detail="Not authenticated"`.
- `GET /admin/stats` with sysadmin JWT → `200` with:
  - `overview.total_users`, `overview.total_sysadmins` (≥ 1), `overview.total_scans`, `overview.total_diseases`
  - `scans_per_disease: [{disease_code, disease_name, scan_count}, ...]`
- `GET /admin/stats` with a non-sysadmin JWT → `403`.

## CI-friendly commands

Fail the pipeline on regressions:

- Liveness + DB:
  - `python backend/connectivity_check.py --base-url http://localhost:8000`
- Liveness + DB + sysadmin seed (stricter):
  - `cd backend && python bootstrap_smoke_test.py --base-url http://localhost:8000`
- Auth router contract:
  - `cd backend && python auth_smoke_test.py --base-url http://localhost:8000`

All three scripts exit `0` on success and `1` on failure.
