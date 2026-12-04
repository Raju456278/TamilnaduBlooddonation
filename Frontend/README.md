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

## Separate deployment

Deploy this `Frontend` folder as a static site, with no build command, and set its output directory to `.`. Before deploying, change `apiBaseUrl` in `static/js/config.js` to the Django deployment's API URL, ending in `/api/v1`. On Django, set `FRONTEND_URL` to the exact HTTPS origin of this frontend; it is added to the API's CORS allow-list.

For the complete Vercel project setup, backend environment variables, persistent database and media requirements, see [the deployment guide](../DEPLOYMENT.md).
