# AR-DermX Web (frontend-web)

Vite + React site: public AR-DermX marketing pages, end-user account (sign up, sign in,
password reset, past results), and the sysadmin console.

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

Marketing home (`/`): full-viewport **`home-flow-gradient`** animated background (warm palette + supplementary peach/coral/green washes), centered hero panel (`home-hero-panel`), footer pinned after flex `main`.

Sign-in and registration (`/login`, `/register`): same **`home-flow-gradient`** background with a centered translucent **`home-hero-panel`** form card (`src/index.css`).

Prefer reduced motion on the OS: gradient animation disables via `prefers-reduced-motion` (same CSS file).

## Routes

| Path | Purpose |
|------|---------|
| `/` | Marketing / product introduction (Sign in / Create account in the header) |
| `/login` | Single sign-in for everyone (email or username + password); sysadmins are sent to `/admin` |
| `/register` | Create account |
| `/forgot-password` | Request password reset |
| `/reset-password` | Set new password with one-time token |
| `/account` | Past scan results (authenticated) |
| `/disease-info` | Disease encyclopedia (authenticated users) |
| `/admin` | Admin dashboard (sysadmin only) |
| `/admin/login` | Redirects to `/login` (legacy bookmarks) |

Design tokens and typography: see [`DESIGN.md`](DESIGN.md).

## Stack

- React 18 + React Router DOM 6
- Tailwind CSS (warm taupe / terracotta / cocoa-brown palette in `tailwind.config.js`; extended `maxWidth["13xl"]` for marketing shell)
- Google Fonts loaded in [`index.html`](index.html): **Roboto** (headings utility), **Lora** (`font-subheading`), **Source Sans Pro** (`font-body`)
- Recharts (`Dashboard.jsx`)

Older references to Playfair Display are obsolete; headings use the Roboto-linked stack in Tailwind theme.

## Auth flow

- JWT stored under `localStorage` key `ardermx.adminToken` (shared session for site
  and admin).
- `POST /api/v1/auth/login` accepts `{ "email", "password" }` **or**
  `{ "user_id", "password" }`; the SPA sends one or the other based on whether the
  identifier contains `@`.
- `POST /api/v1/auth/register` creates an end-user and returns a token.
- `GET /api/v1/auth/me` re-validates on load.
- `GET /api/v1/me/scans` lists past results for the signed-in user.

## Local password reset without email

Set `EXPOSE_PASSWORD_RESET_TOKEN=true` in the backend `.env` so
`POST /api/v1/auth/forgot-password` includes `debug_reset_token` in the JSON response.
Never enable this in production. See `backend/.env.example`.
