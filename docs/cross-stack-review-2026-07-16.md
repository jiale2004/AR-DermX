# Cross-Stack Code Review — 16 Jul 2026

**Scope:** FastAPI/MySQL backend, ML inference and persistence, React/Vite web portal, native SwiftUI host, Unity live scan, Docker, tests, and CI.

**Status:** Review complete. Findings 1, 2, and 4 were resolved on 16 Jul 2026. Finding 3 and remaining hardening work are **deferred under the 17 Jul 2026 development freeze** (baseline `d42700f`) until the owner unfreezes — see [`development-freeze.md`](development-freeze.md).

Related: [`TODO-list.md`](TODO-list.md) · [`handoff.md`](handoff.md) · [`api-contract.md`](api-contract.md) · [`testing-instruction.md`](testing-instruction.md) · [`development-freeze.md`](development-freeze.md)

## Verification baseline

| Check | Result |
|---|---|
| Backend unit/contract suite | **Pass at review** — 26 tests; **29/29 after 16 Jul P0 remediations** |
| Web production build | **Pass** — Vite emitted a 630 kB chunk warning |
| Web lint | **Fail** — `eslint: command not found`; ESLint is not declared |
| Backend static type check | **Not run** — Pyright is not installed |
| Swift-only generic iOS build | **Fail** — current generated project pulled Unity into the default scheme and failed on `il2cpp.a` |
| iOS automated tests | **Insufficient** — one Keychain round-trip test; file identifies itself as a placeholder |
| Repository state before this documentation update | Clean; review was read-only |

The passing backend suite uses partial FastAPI applications, SQLite, and a fake scan service. It does not boot `main.app`, load real ML dependencies, exercise MySQL behaviour, or verify the web/mobile clients.

## Prioritized findings

### P0 — immediate security and integrity work

1. **Resolved 16 Jul 2026 — remove password hashes from `/admin/users`.** `AdminUserDetail` no longer contains `encrypted_password`; an API regression test proves hashes are absent.
2. **Resolved 16 Jul 2026 — redact validation logs.** Structured and unstructured logging now removes Pydantic `input`, passwords, reset/access tokens, authorization/cookie values, Bearer credentials, API keys, and secrets while retaining safe diagnostics.
3. **Stop trusting live-session diagnosis payloads.** Authenticated clients can submit any recognized label/confidence to `/scans/live-session`; persistence must use a server-issued result/session identifier or signed proof. Until then, these rows are prototype/demo-only and unsuitable for trusted clinical records.
4. **Resolved 16 Jul 2026 — keep home demo scans non-persistent.** `HomeScanDemo` now calls tokenless `api.verifyDemoScan(file)`, which cannot add an `Authorization` header. A two-test Node regression proves demo requests are anonymous while user-owned `/scan` uploads retain Bearer auth.

### P1 — security, privacy, and correctness

5. Add rate limits for login, registration, forgot-password, and reset-password. Current middleware protects scan routes only.
6. Implement production password-reset delivery. A token is created, but no email provider sends it when debug exposure is disabled.
7. Add decoded image width/height/total-pixel limits before OpenCV allocation to mitigate decompression bombs.
8. Split Terms/Privacy acceptance from explicit medical-image processing/storage consent; registration currently sets the scan-consent key.
9. Replace web `localStorage` bearer-token storage, enforce HTTPS-only release configuration, and remove the hard-coded iOS LAN API URL from release settings.
10. Make scan file persistence and database writes failure-safe so rollback removes staged/orphaned originals and Grad-CAM files.

### P2 — reliability, scale, and maintainability

11. Repair XcodeGen output so the documented `ARDermX` scheme is truly Swift-only and `ARDermX-Unity` alone links the prebuilt framework.
12. Cancel/drain an in-flight live verify before selecting, saving, and clearing the best session result.
13. Expand CI to boot the real FastAPI app, test MySQL/migrations, run backend lint/type checks, and run web lint/build/tests plus native build/tests.
14. Replace startup `create_all()`/raw `ALTER TABLE` calls with versioned Alembic revisions.
15. Add scan timestamps, model/preprocessing versions, raw/adjusted labels, client source, pagination, retention, and user-deletion workflows.
16. Replace the process-local scan limiter with a shared store before multi-worker deployment; do not let an untrusted header alone select the higher live-poll allowance.
17. Treat an invalid supplied bearer token as authentication failure rather than silently downgrading the request to anonymous.

## Documentation corrections from the review

- Password reset is **prototype-only**, not production-complete, until delivery exists.
- Consent is **partially implemented**, because legal acceptance and scan-storage consent share one client key.
- Admin scan details and password hashes are omitted; the response privacy regression is covered.
- Live-session save works functionally, but stored results are **client-asserted**, require integrity hardening, and are not trusted clinical records.
- The 10 MiB upload cap is complete at the transport/file level; decoded image dimensions remain unbounded.
- Backend contract CI is useful but **not full-stack CI**.
- The repository is a working prototype, not production-ready or deployable to external users without the P0/P1 controls above.

## Recommended execution order

*Deferred until development unfreeze ([`development-freeze.md`](development-freeze.md)).*

1. **Completed 16 Jul 2026:** remove password hashes and sanitize sensitive logs.
2. Secure live-session persistence. Demo-history writes were prevented on 16 Jul 2026.
3. Separate consent records and add auth rate limits/password-reset delivery.
4. Add decoded-image limits and transactional media persistence.
5. Repair the iOS scheme split and live-request cancellation.
6. Expand CI and introduce Alembic, audit fields, pagination, retention, and deletion.

*Last updated: 17 Jul 2026*
