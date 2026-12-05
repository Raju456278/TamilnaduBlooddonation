# Vercel deployment

This repository contains two separate web applications:

- `Backend/` is the Django application. It serves the Django pages, admin,
  forms, and `/api/v1/`.
- `Frontend/` is a standalone static HTML site. Its pages call the Django API.

Deploy them as **two Vercel projects** from the same Git repository. This keeps
the current Django and static-site workflows independent.

## 1. Deploy the Django backend

Create a Vercel project connected to this repository and set its **Root
Directory** to `Backend`. Vercel detects the Python function in `api/index.py`.
The backend `vercel.json` collects Django static assets into `public/static`
and routes application requests to the WSGI entry point. In the Vercel project
settings, enable **Include source files outside of the Root Directory in the
Build Step** because Django's static source files are in the sibling `Frontend`
directory.

Before deploying, add these environment variables to the backend Vercel
project (Production and Preview as appropriate):

| Variable | Required value |
| --- | --- |
| `DJANGO_SECRET_KEY` | A new, random secret of at least 50 characters; do not reuse the development key. |
| `DJANGO_DEBUG` | `false` |
| `DJANGO_ALLOWED_HOSTS` | Backend hostnames only, comma-separated, without schemes. Include the Vercel production hostname and any custom domain. |
| `DB_ENGINE` | `mysql` |
| `DB_HOST` | Hostname of a persistent, externally managed MySQL database. |
| `DB_PORT` | Database port (usually `3306`). |
| `DB_NAME` | Database name. |
| `DB_USER` | Database username. |
| `DB_PASSWORD` | Database password. |
| `AWS_STORAGE_BUCKET_NAME` | S3-compatible bucket for uploaded profile images. |
| `AWS_S3_REGION_NAME` | Bucket region. |
| `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` | Credentials restricted to the media bucket. |
| `FRONTEND_URL` | Exact HTTPS origin of the deployed standalone frontend, with no trailing slash. |

For S3-compatible storage such as Cloudflare R2, also set
`AWS_S3_ENDPOINT_URL`. Set `AWS_S3_CUSTOM_DOMAIN` if the bucket is served
through a public media domain. Upload
`Backend/media/profile_pictures/default.png` to the bucket at
`profile_pictures/default.png` so the default account image is available.

Vercel's writable filesystem is temporary. The Django settings intentionally
reject SQLite and local-only media storage on Vercel, so user and request data
must use the persistent MySQL database and profile uploads must use the
configured bucket. Do not copy the development `db.sqlite3` to Vercel.

Apply migrations against the external database before routing live traffic.
From `Backend/`, with the same database environment variables configured:

```powershell
python manage.py migrate
```

The Vercel build runs `python manage.py collectstatic --noinput`; migrations
must not run as part of a serverless build.

## 2. Deploy the standalone frontend

Create a second Vercel project from the same repository and set its **Root
Directory** to `Frontend`. It is a static site: use no build command and set
the output directory to `.`. `Frontend/static/js/config.js` uses the local
Django server on `localhost` and the configured production backend
(`https://tamilnadu-blooddonation-ten.vercel.app/api/v1`) everywhere else. If
you deploy the backend under another hostname, update that production URL to
the backend's HTTPS origin plus `/api/v1`.

Set the backend's `FRONTEND_URL` to the exact deployed frontend HTTPS origin,
then redeploy the backend so its API CORS policy allows the static site. Add
any custom backend origin to `CSRF_TRUSTED_ORIGINS` and
`DJANGO_ALLOWED_HOSTS` as needed.

After both projects are deployed, verify these URLs return HTTP 200 JSON from
the backend: `/api/v1/stats/`, `/api/v1/districts/`, `/api/v1/donors/`,
`/api/v1/requests/`, and `/api/v1/blood-banks/`. Also open the frontend and
confirm its statistics and directory pages load without a CORS or network
error. A Vercel `FUNCTION_INVOCATION_FAILED` response indicates a backend
runtime/configuration problem; confirm the required backend environment
variables above are set before testing the frontend connection.

## Local checks

From `Backend/`, run Django's checks and tests using the project's Python
environment:

```powershell
python manage.py check
python manage.py test
```
