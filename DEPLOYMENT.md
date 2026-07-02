# Deploying the LIS Backend (so the mobile app can reach it)

The mobile app needs your Django API on a **public HTTPS URL**. Below is the
quickest free path (Render.com); Railway, Fly.io, or PythonAnywhere work
similarly since the project already reads its config from environment
variables (`DATABASE_URL`, `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, etc.).

## Option A: Render.com (recommended, free tier)

1. Push this project to a GitHub repo (Render deploys from Git).
2. On [render.com](https://render.com) → **New +** → **Web Service** → connect your repo.
3. Settings:
   - **Build Command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput`
   - **Start Command:** `gunicorn lab_project.wsgi:application --bind 0.0.0.0:$PORT` (already in `Procfile`, Render picks it up automatically)
4. Add a **PostgreSQL** database (Render → New + → PostgreSQL, free tier) and
   copy its **Internal Database URL**.
5. Environment variables on the web service:
   | Key | Value |
   |---|---|
   | `SECRET_KEY` | a long random string |
   | `DEBUG` | `False` |
   | `ALLOWED_HOSTS` | `your-app-name.onrender.com` |
   | `DATABASE_URL` | (paste the Postgres URL from step 4) |
   | `EMAIL_BACKEND` | `django.core.mail.backends.smtp.EmailBackend` |
   | `EMAIL_HOST` | your SMTP host (e.g. Gmail, SendGrid, Mailgun) |
   | `EMAIL_HOST_USER` | SMTP username |
   | `EMAIL_HOST_PASSWORD` | SMTP password / API key |
   | `DEFAULT_FROM_EMAIL` | e.g. `no-reply@yourlab.com` |

   (Leave `EMAIL_BACKEND` unset to just print OTPs to Render's logs while
   testing — nothing will actually be emailed to patients until you configure
   real SMTP credentials.)
6. Deploy. Your API root will be `https://your-app-name.onrender.com/api/v1/`.
7. Put that URL (with `/portal` appended) into the mobile app's `src/config.js`.

## Option B: Any other host

The same environment variables apply anywhere that can run
`pip install -r requirements.txt` and `gunicorn lab_project.wsgi:application`.
Postgres is recommended for production; SQLite (the default) works but isn't
ideal for a live multi-user service.

## SMS for OTPs (optional upgrade)

Right now OTPs are sent by **email** if the patient has one on file, falling
back to a console/log print for SMS (`portal/utils.py: send_otp`). To send
real text messages, sign up with an SMS gateway (Twilio, MSG91, etc.) and
fill in the `TODO` in that function with their API call — a few lines.

## Before going live

- Set `DEBUG=False` and a real random `SECRET_KEY`.
- Restrict `ALLOWED_HOSTS` to your real domain.
- Use HTTPS (Render/Railway provide this automatically).
- Consider adding rate limiting (DRF throttling) to `/request-otp/` and
  `/verify-otp/` beyond the basic cooldown/attempt limits already built in,
  if you expect public internet traffic.
