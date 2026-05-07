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
  `example@email.com` in the “Email or user ID” field (plus password).

## Routes

| Path | Purpose |
|------|---------|
| `/` | Marketing / product introduction (Sign in / Create account in the header) |
| `/login` | Single sign-in for everyone (email or user ID + password); sysadmins are sent to `/admin` |
| `/register` | Create account |
| `/forgot-password` | Request password reset |
| `/reset-password` | Set new password with one-time token |
| `/account` | Past scan results (authenticated) |
| `/admin` | Admin dashboard (sysadmin only) |
| `/admin/login` | Redirects to `/login` (legacy bookmarks) |

Design tokens and typography: see [`DESIGN.md`](DESIGN.md).

## Stack

- React 18 + React Router DOM 6
- Tailwind CSS (60-30-10 palette, Playfair Display + Lora + Source Sans Pro)
- Recharts (`Dashboard.jsx`)

## Auth flow

- JWT stored under `localStorage` key `ardermx.adminToken` (shared session for site
  and admin).
- `POST /api/v1/auth/login` with `{ "email", "password" }` or `{ "user_id", "password" }`.
- `POST /api/v1/auth/register` creates an end-user and returns a token.
- `GET /api/v1/auth/me` re-validates on load.
- `GET /api/v1/me/scans` lists past results for the signed-in user.

## Local password reset without email

Set `EXPOSE_PASSWORD_RESET_TOKEN=true` in the backend `.env` so
`POST /api/v1/auth/forgot-password` includes `debug_reset_token` in the JSON response.
Never enable this in production. See `backend/.env.example`.
