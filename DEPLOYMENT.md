# Vercel deployment

This repository contains two web applications that are served by **one Vercel
project and one domain**:

- `Frontend/` is the static HTML, CSS, and JavaScript site.
- `Backend/` is the Django application, including its API, admin, forms, and
  server-rendered pages.

Vercel first serves a matching static file from the generated `public/`
directory. Requests that do not match a static file are rewritten to the
Django function at `api/index.py`. This lets both applications run together
without a second Vercel project or cross-origin API calls.

## Create the Vercel project

1. Import this Git repository into Vercel as **one project**.
2. Set **Root Directory** to the repository root (leave the default; do not
   select `Backend` or `Frontend`).
3. Use the root `vercel.json` settings. It installs the Python dependencies,
   runs `vercel_build.py`, publishes `public/`, and routes unmatched requests
   to the Django function.
4. Configure the environment variables below for Production and Preview as
   appropriate.

The build copies the standalone frontend into `public/` and runs Django
`collectstatic` into `public/static/`. The same-origin API URL is `/api/v1`, so
no separate frontend hostname or `FRONTEND_URL` is needed.

## Configure environment variables

| Variable | Required value |
| --- | --- |
| `DJANGO_SECRET_KEY` | A new, random secret of at least 50 characters; do not reuse the development key. |
| `DJANGO_DEBUG` | `false` |
| `DJANGO_ALLOWED_HOSTS` | Vercel/custom hostnames, comma-separated without schemes. Vercel's deployment hostname is also added automatically. |
| `DB_ENGINE` | `mysql` |
| `DB_HOST` | Hostname of a persistent, externally managed MySQL database. |
| `DB_PORT` | Database port (usually `3306`). |
| `DB_NAME` | Database name. |
| `DB_USER` | Database username. |
| `DB_PASSWORD` | Database password. |
| `AWS_STORAGE_BUCKET_NAME` | S3-compatible bucket for uploaded profile images. |
| `AWS_S3_REGION_NAME` | Bucket region. |
| `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` | Credentials restricted to the media bucket. |

For S3-compatible storage such as Cloudflare R2, also set
`AWS_S3_ENDPOINT_URL`. Set `AWS_S3_CUSTOM_DOMAIN` if the bucket is served
through a public media domain. Upload
`Backend/media/profile_pictures/default.png` to the bucket at
`profile_pictures/default.png` so the default account image is available.

Vercel's writable filesystem is temporary. Django intentionally rejects SQLite
and local-only media storage on Vercel, so user and request data must use the
persistent MySQL database and profile uploads must use the configured bucket.
Do not copy the development `db.sqlite3` to Vercel.

If another website will call the API from a different origin, set
`CORS_ALLOWED_ORIGINS` to its exact HTTPS origin(s), comma-separated. The
single-domain frontend in this repository does not need this setting.

## Database migrations

Apply migrations against the external database before routing live traffic.
From `Backend/`, with the same database environment variables configured:

```powershell
python manage.py migrate
```

The Vercel build runs `python manage.py collectstatic --noinput` through
`vercel_build.py`; migrations must not run as part of a serverless build.

## Verify the deployment

Open the deployed site's homepage and confirm its CSS, JavaScript, and data
load. Then verify these same-domain API URLs return HTTP 200 JSON:

- `/api/v1/stats/`
- `/api/v1/districts/`
- `/api/v1/donors/`
- `/api/v1/requests/`
- `/api/v1/blood-banks/`

Also test `/admin/` and a Django page. A Vercel `FUNCTION_INVOCATION_FAILED`
response indicates a backend runtime/configuration problem; confirm the
environment variables above are set.

## Local checks

From `Backend/`, run Django's checks and tests using the project's Python
environment:

```powershell
python manage.py check
python manage.py test
```
