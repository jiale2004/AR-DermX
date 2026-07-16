# Testing Instruction (Postman Desktop)

This guide gives copy-paste test scripts for your AR-DermX health checks and the exact setup flow in Postman Desktop.

## Related guides

- Image upload verification (`POST /api/v1/scans/verify`) using `assets/sample_scans/`:
  - [`image-verification-instruction.md`](image-verification-instruction.md)
  - Optional `body_part` form field for **anatomical prior filtering** — see [`anatomical-prior-filtering.md`](anatomical-prior-filtering.md)
- Auth / scan persistence / **upload size + rate limits** (HTTP **413** / **429**): [`api-contract.md`](api-contract.md)
- Cross-stack verification baseline and uncovered risks: [`cross-stack-review-2026-07-16.md`](cross-stack-review-2026-07-16.md)
- Requires local **`backend/models/run004.weights.h5`** (default), `"model_ready": true`, and non-null `gradcam_image_base64` when Grad-CAM succeeds.

## 1) Prerequisites

- Backend API running at `http://localhost:8000`
- Endpoints available:
  - `GET /api/v1/health`
  - `GET /api/v1/health/db`
- MySQL running (for DB health to pass)

## Automated verification status (16 Jul 2026)

| Check | Current result |
|---|---|
| `python -m unittest discover -s backend/tests -v` | **29 passed** with the repository virtual environment, including admin hash-exposure and log-redaction regressions |
| `npm run build` in `frontend-web` | **Passed**; large ~630 kB JavaScript chunk warning |
| `npm test` in `frontend-web` | **2 passed** — demo requests omit `Authorization`; authenticated uploads retain Bearer auth |
| `npm run lint` in `frontend-web` | **Failed** — ESLint is not installed/declared |
| Real `main.app` startup under lightweight CI dependencies | **Not covered** |
| MySQL migration/integration suite | **Not covered** |
| Web component/auth/route tests | **Not present beyond the API authorization-header regression** |
| iOS tests | One placeholder Keychain round-trip test; no network/scan tests |

Passing backend contract tests use SQLite and a fake scan service. The web Node test proves the request authorization boundary but does not exercise a browser-rendered component or a real backend/history database. The suites do not prove MySQL, TensorFlow/OpenCV imports, real model startup, media rollback, full web behaviour, or iOS/Unity behaviour.

## 2) Create a Postman Environment

1. Open Postman Desktop.
2. Go to **Environments** -> **Create Environment**.
3. Name it: `AR-DermX Local`.
4. Add variables:
   - `baseUrl` = `http://localhost:8000`
   - `expectedAppName` = `AR-DermX API`
   - `expectedVersion` = `0.1.0`
5. Save environment.
6. Select `AR-DermX Local` from the top-right environment dropdown.

## 3) Create Collection and Requests

1. Create a new collection: `AR-DermX API`.
2. Add request #1:
   - Name: `Liveness Check`
   - Method: `GET`
   - URL: `{{baseUrl}}/api/v1/health`
3. Add request #2:
   - Name: `Database Connectivity Check`
   - Method: `GET`
   - URL: `{{baseUrl}}/api/v1/health/db`

## 4) Test Script for Liveness Check

In request `Liveness Check`, open the **Tests** tab and paste:

```javascript
pm.test("HTTP status is 200", function () {
  pm.response.to.have.status(200);
});

pm.test("Response is JSON", function () {
  pm.response.to.be.json;
});

const body = pm.response.json();

pm.test("status is ok", function () {
  pm.expect(body.status).to.eql("ok");
});

pm.test("app name is correct", function () {
  pm.expect(body.app).to.eql(pm.environment.get("expectedAppName"));
});

pm.test("version is correct", function () {
  pm.expect(body.version).to.eql(pm.environment.get("expectedVersion"));
});

// Optional: keep a value for chained tests
pm.environment.set("lastHealthStatus", body.status);
```

## 5) Test Script for Database Connectivity Check

In request `Database Connectivity Check`, open the **Tests** tab and paste:

```javascript
pm.test("HTTP status is 200", function () {
  pm.response.to.have.status(200);
});

pm.test("Response is JSON", function () {
  pm.response.to.be.json;
});

const body = pm.response.json();

pm.test("status is ok", function () {
  pm.expect(body.status).to.eql("ok");
});

pm.test("database is reachable", function () {
  pm.expect(body.database).to.eql("reachable");
});
```

## 6) Optional Negative Test (DB Down Scenario)

Use this version only when you intentionally stop DB to verify failure behavior.

```javascript
pm.test("HTTP status is 503 when DB is down", function () {
  pm.response.to.have.status(503);
});

pm.test("Error response has detail.status=error", function () {
  pm.response.to.be.json;
  const body = pm.response.json();
  pm.expect(body.detail.status).to.eql("error");
});
```

## 7) Run the Tests

1. Open the collection `AR-DermX API`.
2. Click **Run collection**.
3. Run in this order:
   - `Liveness Check`
   - `Database Connectivity Check`
4. Confirm all tests pass.

## 8) Common Failures and Fixes

- `ECONNREFUSED` or timeout:
  - API not running or wrong `baseUrl`.
- `Database Connectivity Check` returns `503`:
  - MySQL not running or incorrect `DATABASE_URL`.
- `app/version assertion failed`:
  - Environment expected values differ from backend config.

## 10) Profile and encyclopedia (UAT checklist)

Aligns with dissertation test plan §3.6.1 (profile update, encyclopedia search).

**Profile (`PATCH /me/profile`)**

1. Sign in and call `GET /auth/me` — note `display_name`, `age`, `sex`, `phone`, `city` (initially `null`).
2. `PATCH` with sample values; confirm `GET /auth/me` echoes updates.
3. iOS: Settings → Profile → Save; keyboard should dismiss; Home greeting uses display name.
4. Web: `/account` → Save profile; fields persist after reload.

**Encyclopedia search**

1. Web `/disease-info` — search “melanoma”, “acne”, “fungal”; empty query shows all 10 cards.
2. iOS Info tab — use search bar; works offline (bundled data).

**Deferred:** Find Doctor (FR-07) — not implemented; see [`TODO-list.md`](TODO-list.md).

## 11) Quick Backend Startup Reminder

From project root:

```bash
docker compose up -d
```

Then verify:

```bash
curl http://localhost:8000/api/v1/health
curl http://localhost:8000/api/v1/health/db
```
