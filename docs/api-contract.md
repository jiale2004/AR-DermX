# API Contract (v1)

Base path: `/api/v1`. OpenAPI UI (Swagger / ReDoc) is **disabled** in `backend/main.py`. Schemas live under `backend/app/schemas/`. Detailed scan field docs: [`image-verification-instruction.md`](image-verification-instruction.md), [`anatomical-prior-filtering.md`](anatomical-prior-filtering.md). Auth smoke tests: [`connectivity-testing.md`](connectivity-testing.md).

> **Security review status (16 Jul 2026):** This documents current runtime behaviour, including known unsafe behaviour. Do not treat the contract as production-approved. See [`cross-stack-review-2026-07-16.md`](cross-stack-review-2026-07-16.md).

## Auth

| Method | Path | Auth | Notes |
| ------ | ---- | ---- | ----- |
| POST | `/auth/register` | Public | Body: `username`, `email`, `password` → JWT |
| POST | `/auth/login` | Public | Exactly one of `email` **or** `user_id` + `password` → JWT |
| POST | `/auth/forgot-password` | Public | Creates a token; may return `debug_reset_token` locally. **No production email delivery exists yet.** |
| POST | `/auth/reset-password` | Public | One-time token + new password |
| GET | `/auth/me` | Bearer JWT | Current user + profile fields |

### Login identifiers

End users typically sign in with email:

```json
{ "email": "user@example.com", "password": "…" }
```

Bootstrap sysadmin (and tools that key by username) use `user_id`:

```json
{ "user_id": "sysadmin", "password": "123" }
```

Sending both or neither returns **422**.

Auth routes are not rate-limited yet. Add IP/account-aware limits before shared deployment. Invalid bearer tokens supplied to optional-auth scan routes are currently treated as anonymous rather than returning 401; this downgrade is pending correction.

## Scans

| Method | Path | Auth | Notes |
| ------ | ---- | ---- | ----- |
| POST | `/scans/verify` | **Public** (optional JWT) | Multipart `image` + optional `body_part` |
| POST | `/scans/verify-raw` | **Public** (optional JWT) | Raw JPEG body; used by live AR |
| POST | `/scans/live-session` | Optional JWT | Soft auth: without JWT returns `saved: false`; authenticated label/confidence are client-asserted prototype data, not trusted clinical records |

### Auth and persistence matrix (`/scans/verify`, `/scans/verify-raw`)

| Scenario | Inference | Persist to DB + disk |
| -------- | --------- | -------------------- |
| No JWT | Yes | No |
| Valid JWT, no live-poll header | Yes | Yes (`scan_mode=static_capture`) |
| Valid JWT + `X-Live-Scan-Poll: 1` | Yes (live mode) | **No** |
| No JWT + live poll | Yes (live mode) | No |

Live poll (`X-Live-Scan-Poll: 1` / `true` / `yes`) also skips the image quality gate and Grad-CAM, and may return `detections[]` (YOLO box + EfficientNet crop).

Home sample demo and anonymous Postman uploads work **without** `Authorization`. History persistence requires a Bearer token and a non-live request. The web home demo uses the dedicated `api.verifyDemoScan(file)` client method, which accepts no token and therefore remains anonymous/non-persistent even while the visitor is signed in. Authenticated uploads on `/scan` continue to use `api.verifyScan(token, file)` and are persisted normally.

### Upload and rate limits

- Scan images are limited to `MAX_SCAN_UPLOAD_BYTES` bytes (default **10 MiB**).
- Oversized multipart or raw requests return **413** before inference or persistence.
- Static verification allows `SCAN_STATIC_RATE_LIMIT_REQUESTS` requests per rolling window (default **10 per 60 seconds** per client IP).
- Live polling has a separate allowance, `SCAN_LIVE_RATE_LIMIT_REQUESTS` (default **60 per 60 seconds**) so two-second Unity polling is not consumed by static scans.
- Live-session saves default to **10 per 60 seconds**.
- Exceeding an allowance returns **429** with a `Retry-After` response header.
- The byte cap does **not** yet enforce decoded width, height, or total pixels; decompression-bomb protection remains pending.

The current limiter is process-local and resets on API restart. A multi-worker or multi-instance deployment should use a shared store such as Redis.

## Account (`/me`)

| Method | Path | Auth | Notes |
| ------ | ---- | ---- | ----- |
| PATCH | `/me/profile` | Bearer JWT | Optional profile fields |
| GET | `/me/scans` | Bearer JWT | History; `confidence_score` is **0–100** |
| GET | `/me/scans/{id}` | Bearer JWT | Detail + media flags |
| GET | `/me/scans/{id}/original` | Bearer JWT | Stored original image |
| GET | `/me/scans/{id}/gradcam` | Bearer JWT | Stored Grad-CAM overlay |

## Admin (sysadmin JWT)

| Method | Path | Notes |
| ------ | ---- | ----- |
| GET | `/admin/stats` | Overview + scans-per-disease |
| GET | `/admin/users` | Users + `scan_count`; password hashes and per-user scan details are never serialized |
| GET | `/admin/diseases` | `disease_info` rows + scan counts |
| PATCH | `/admin/diseases/{code}` | Update name / description / clinical advice |

## Error-log privacy

Disk error logs retain safe operational context such as method, path, status,
field location, and validation message. Before writing, the logger recursively
redacts Pydantic `input` values and password, token, authorization, cookie,
API-key, and secret fields. Bearer credentials and common unstructured
key/value secret formats are also redacted. API validation responses retain
their existing HTTP contract; the redaction boundary applies to server logs.

## Live-session integrity limitation

`POST /scans/live-session` currently persists the label and confidence supplied
by the authenticated client without binding them to a server-issued inference
result. A modified client can therefore submit a recognized but fabricated
result. These rows are suitable only for prototype demonstrations and are
**not suitable for trusted clinical records**. Server-issued or signed inference
proof remains required before this endpoint can provide trustworthy history.

## Health

| Method | Path | Auth |
| ------ | ---- | ---- |
| GET | `/health` | Public |
| GET | `/health/ready` | Public |
| GET | `/health/db` | Public |

`GET /health` is a lightweight process-liveness check and returns **200** while
the API process is serving requests. `GET /health/ready` reads an in-memory
snapshot of the application-owned model services; it does not load models or
query the database.

Readiness fields are `status` (`ready` or `degraded`), `classifier_ready`,
`classifier_model`, `yolo_enabled`, `yolo_ready`, and `yolo_model`. Model
identifiers are sanitized artifact basenames and never contain absolute paths.
The endpoint returns **503** when the required EfficientNet-B0 classifier is not
ready. It returns **200** when the classifier is ready; an enabled but unavailable
optional YOLO detector produces `status: "degraded"` without changing that HTTP
status. Disabled YOLO does not reduce readiness.

## Development defaults (not for production)

| Item | Default | Source |
| ---- | ------- | ------ |
| Sysadmin | `sysadmin` / password `123` / `example@email.com` | `backend/app/db/init_db.py` |
| `SECRET_KEY` | Required, minimum 32 characters | Set in ignored `backend/.env` or the root Compose `.env`; generate with `openssl rand -hex 32` |
| Compose MySQL | User `ardermx`, required non-default passwords, DB `ar_dermx` | Copy `.env.example` to ignored `.env`; `MYSQL_PASSWORD` must match `DATABASE_URL` |

Replace these before any shared or production deployment.
