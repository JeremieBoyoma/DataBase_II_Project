# DataBase_II_Project
# Music Festival and Concert Management System

A Flask web app to manage festivals, concerts, artists, ticket sales and users, with role-based access (Admin, Event Manager, Ticket Officer, Customer).

> Current version: front end with demo data stored in memory. Changes are lost when the server stops. The real database is coming next.

## Run the site (Windows)

1. Install Python 3 from https://www.python.org/downloads/ and tick **Add python.exe to PATH** during installation.
2. Download this project (**Code > Download ZIP**) and extract it.
3. Double-click **run.bat**.

The script creates the environment, installs Flask, starts the server and opens http://127.0.0.1:5000 in your browser. Keep the black window open while you use the site.

## Run manually (any system)

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000.

## Demo accounts

| Role | Username | Password |
|---|---|---|
| Admin | admin | admin123 |
| Event Manager | manager | manager123 |
| Ticket Officer | officer | officer123 |
| Customer | client | client123 |

## Project structure

- `app.py`: routes, sessions, role checks, validation
- `data.py`: demo data and data access functions (to be replaced by SQL)
- `main.py`: beginner-friendly FastAPI backend
- `test_api.py`: small tests for the FastAPI backend
- `templates/`: Jinja2 pages (do not open them directly, they need the Flask server)
- `static/style.css`: custom styles
- `run.bat`: one-click launcher for Windows

## FastAPI backend

The FastAPI backend is separate from the current Flask website. It uses the same
in-memory demo data from `data.py`, so it is easy to understand and test before
connecting Supabase.

### Run the backend

Install the requirements:

```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows
pip install -r requirements.txt
```

Start the API:

```bash
python -m uvicorn main:app --reload
```

Open:

- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

On Windows, you can instead double-click `run_api.bat`.

### API areas

- `/api/festivals`: create, read, update and delete festivals
- `/api/artists`: create, read, update and delete artists
- `/api/concerts`: create, read, update and delete concerts
- `/api/tickets`: create, read and delete tickets
- `/api/users`: create, read, update and delete users
- `/api/login`: simple demo login
- `/api/reports`: ticket and revenue reports
- `/api/roles`: available roles

The API documentation at `/docs` lets you try every endpoint without writing a
frontend first. The current backend still stores changes in memory. Later,
replace the `data.py` calls in `main.py` with Supabase queries.

### Run the backend tests

```bash
python -m unittest test_api.py
```