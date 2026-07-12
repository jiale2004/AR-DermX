# AR-DermX Web (frontend-web)

Vite + React site: public AR-DermX marketing pages, end-user account (sign up, sign in,
password reset, profile, past results), and the sysadmin console.

## Quick start

```bash
cd frontend-web
npm install
cp .env.example .env   # adjust VITE_API_BASE_URL if backend is not on localhost:8000
npm run dev
```

Backend must be running (`uvicorn main:app --reload` in `backend/`). The `sysadmin`
seed is created automatically on first backend startup when no sysadmin exists.

Default sysadmin credentials (from `app/db/init_db.py`):

- User ID: `sysadmin`
- Password: `123`
- Email: `example@email.com` — sign-in at `/login` with **either** `sysadmin` or
  `example@email.com` in the “Email or username” field (plus password).

## Landing and auth visuals

Marketing and auth routes use **`MarketingShell`**: light clinical gradient backdrop (`#F7FAFC` → `#EAF1FB`) with navy header/footer bands (`#0A2947`). Primary actions use **`btn-accent`** (`#4274D9` → navy gradient). Content uses **`home-hero-panel`** white cards.

Design tokens: [`tailwind.config.js`](tailwind.config.js), [`src/index.css`](src/index.css), [`DESIGN.md`](DESIGN.md). Figma reference: page `00 Web UI Prototype` in file `j7UsoTFS7GbEXI0r7H8bLO`.

Prefer reduced motion: gradient remains static (no WebGL animation).

## Routes

| Path | Purpose |
|------|---------|
| `/` | Marketing home with **sample scan demo** (`#try-scan`, no login) |
| `/login` | Single sign-in for everyone (email or username + password); sysadmins are sent to `/admin` |
| `/register` | Create account |
| `/forgot-password` | Request password reset |
| `/reset-password` | Set new password (token in query or form) |
| `/account` | Profile editor + past scan results |
| `/scan` | Upload a skin photo (`POST /scans/verify` — raw model + Grad-CAM; login required) |
| `/disease-info` | Disease encyclopedia with **search** (10 Run 004 classes, WHO/NIH sources) |
| `/admin` | Sysadmin dashboard (authenticated sysadmin only) |

## Profile (`/account`)

Authenticated users can update optional profile fields via `PATCH /api/v1/me/profile`:

- Display name, age (1–120), sex, phone, city
- Username and email are read-only (login identifiers)

`GET /api/v1/auth/me` returns the same fields after save.

## Scan flows

**Home demo (`#try-scan`)** — visitors pick a bundled sample image from `public/samples/`; `api.verifyScan()` runs without JWT and without `body_part` (raw Run 004 classifier + Grad-CAM). Jul 2026 samples: psoriasis `sample_scan_11(P).png`, acne `sample_scan_03(AC).png`, fungal ringworm `sample_scan_11(FR).jpg`, atopic `sample_scan_12(AT).png`.

**Protected `/scan`** — signed-in users upload their own image; same raw-model contract (no anatomical prior picker). History persistence requires backend support when `body_part` is omitted.

iOS static capture still supports optional body-part priors when `ScanFeatureFlags.isBodyPartSelectionEnabled` is `true` — see [`docs/anatomical-prior-filtering.md`](../docs/anatomical-prior-filtering.md).

## Environment

| Variable | Default | Purpose |
|----------|---------|---------|
| `VITE_API_BASE_URL` | `http://localhost:8000` | FastAPI host (API prefix `/api/v1` is appended in code) |

See `.env.example` and [`DESIGN.md`](DESIGN.md) for the web design system.
