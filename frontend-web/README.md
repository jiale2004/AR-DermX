# AR-DermX Admin (frontend-web)

Vite + React admin portal for the AR-DermX middleware.

## Quick start

```bash
cd frontend-web
npm install
cp .env.example .env   # adjust VITE_API_BASE_URL if backend is not on localhost:8000
npm run dev
```

Backend must be running (`uvicorn main:app --reload` in `backend/`) and the
`sysadmin` seed must exist (created automatically on first backend startup).

Default sysadmin credentials (from `app/db/init_db.py`):

- Email: `example@email.com`
- Password: `123`

## Stack

- React 18 + React Router DOM 6
- Tailwind CSS (60-30-10 palette, Playfair Display + Source Sans Pro)
- Recharts (ready to wire into `Dashboard.jsx`)

## Auth flow

- `POST /api/v1/auth/login` returns a JWT; token is stored in `localStorage`.
- `GET /api/v1/auth/me` re-validates the token on app load.
- `ProtectedRoute` gates every route except `/login`.
