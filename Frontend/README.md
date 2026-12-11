# Standalone HTML frontend

This site uses plain HTML, CSS, and JavaScript. It reads public data from the Django API:

- `/api/v1/stats/`
- `/api/v1/districts/`
- `/api/v1/donors/`
- `/api/v1/requests/`
- `/api/v1/blood-banks/`

## Local development

Start Django in one terminal from the repository root:

```powershell
.\Backend\.venv\Scripts\python.exe .\Backend\manage.py runserver 127.0.0.1:8000
```

Serve this folder in a second terminal:

```powershell
.\Backend\.venv\Scripts\python.exe -m http.server 5173 --directory .\Frontend
```

Open `http://localhost:5173/`. The API URL for local development is configured in `static/js/config.js`.

## Deployment

Deploy the repository as one Vercel project with the repository root as its
Root Directory. The root build copies this site into the static output and
routes API and other unmatched paths to Django. In production the frontend
uses the same-domain `/api/v1` URL; local development continues to use the
local Django server.

For the complete Vercel project setup, backend environment variables,
persistent database, and media requirements, see
[the deployment guide](../DEPLOYMENT.md).
