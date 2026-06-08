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

Marketing and auth routes use **`MarketingShell`**: WebGL fluid backdrop (`#012696` / `#A4E2C6`, speed ~0.6) plus SVG film grain at 8% overlay blend. Content uses **`home-hero-panel`** glass cards.

Prefer reduced motion: WebGL hides and a static blue-to-mint gradient is shown (`src/index.css`).

## Routes

| Path | Purpose |
|------|---------|
| `/` | Marketing / product introduction (Sign in / Create account in the header) |
| `/login` | Single sign-in for everyone (email or username + password); sysadmins are sent to `/admin` |
| `/register` | Create account |
| `/forgot-password` | Request password reset |
| `/reset-password` | Set new password (token in query or form) |
| `/account` | Authenticated user home / past results |
| `/disease-info` | Disease encyclopedia (10 Run 004 classes, WHO/NIH sources) |
| `/admin` | Sysadmin dashboard (authenticated sysadmin only) |

Scan upload with **anatomical prior filtering** and **Grad-CAM** is implemented on **iOS** first; web scan UI is planned — see [`docs/anatomical-prior-filtering.md`](../docs/anatomical-prior-filtering.md).

## Environment

| Variable | Default | Purpose |
|----------|---------|---------|
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000/api/v1` | FastAPI backend base URL |

See `.env.example` and [`DESIGN.md`](DESIGN.md) for the web design system.
