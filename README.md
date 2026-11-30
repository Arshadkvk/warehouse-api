# Warehouse API

Django REST Framework API for warehouse inventory, pallet movements, shuttle monitoring, user administration, and occupancy analytics.

## Local setup

Run from the repository root in Windows CMD.

```cmd
python -m venv env
env\Scripts\activate.bat
python -m pip install -r requirements.txt
```

Create a local `.env` with the following settings. Replace all credential placeholders and use three distinct account usernames.

```dotenv
SECRET_KEY=replace-with-a-local-secret
DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:5173
EVAL_ADMIN_USERNAME=demo_admin
EVAL_ADMIN_PASSWORD=replace-with-admin-password
EVAL_AUDITOR_USERNAME=demo_auditor
EVAL_AUDITOR_PASSWORD=replace-with-auditor-password
EVAL_TECHNICIAN_USERNAME=demo_technician
EVAL_TECHNICIAN_PASSWORD=replace-with-technician-password
```

Django uses local SQLite by default. To use Neon, set `DATABASE_URL` to the full PostgreSQL connection string, including its SSL parameters, and leave `SQLITE_PATH` unset or empty. Keep `.env` and credentials outside version control.

```cmd
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

The API listens at `http://127.0.0.1:8000`. Check `/health/` for an HTTP response from Django. The health endpoint performs no database query. The API routes start at `/api/auth/`, `/api/users/`, `/api/warehouse/`, and `/api/dashboard/`.

Use a dedicated demo database for `seed_demo`. The command initializes the layout and creates or updates the three configured accounts, including their passwords. It adds demo pallets and occupancy history when inventory is uninitialized. To initialize only the layout, run `python manage.py initialize_warehouse`.

## Deployment

Set `SECRET_KEY`, `DATABASE_URL`, and `CORS_ALLOWED_ORIGINS` in the host environment. Use the deployed frontend origin for CORS and keep `DEBUG=False`. Set `DJANGO_ALLOWED_HOSTS` if needed. Render's `RENDER_EXTERNAL_HOSTNAME` is automatically added when present.

`bash build.sh` installs dependencies, collects static files, and applies migrations. The WSGI start command is `gunicorn config.wsgi:application`.
