# DataBase_II_Project
# Music Festival and Concert Management System

A web app to manage festivals, concerts, artists, ticket sales and users, with role-based access (Admin, Event Manager, Ticket Officer, Customer).

## Architecture

- **Frontend (`app.py`, `api_client.py`, `templates/`, `static/`)**: Flask web interface that sends all data requests to the FastAPI backend.
- **Backend (`backend/main.py`, `backend/schemas.py`, `backend/database.py`)**: Beginner-friendly FastAPI REST API. Uses demo data by default, and connects automatically to **Supabase** when `.env` is configured.
- **Database Schema (`backend/schema.sql`)**: PostgreSQL tables and demo seed data for Supabase.

## Run the site (Windows)

1. Install Python 3 from https://www.python.org/downloads/ and tick **Add python.exe to PATH** during installation.
2. Download this project and extract it.
3. Double-click **run.bat** — it launches both the FastAPI backend (port 8000) and the Flask frontend (port 5000).

## Run manually (any system)

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

Open two terminals:

1. Start the FastAPI backend:
```bash
uvicorn backend.main:app --reload --port 8000
```

2. Start the Flask frontend:
```bash
python app.py
```

- Frontend: http://127.0.0.1:5000
- FastAPI Swagger Docs: http://127.0.0.1:8000/docs

## Connect Supabase (PostgreSQL SQL)

1. Copy `.env.example` to `.env`.
2. Run `backend/schema.sql` inside your Supabase **SQL Editor**.
3. In Supabase, click **Connect** (top bar) → **Session pooler** and copy the PostgreSQL URI into `DATABASE_URL` in `.env` (replace `[YOUR-PASSWORD]` with your database password).
4. Restart the FastAPI server (`http://127.0.0.1:8000/` will show `"database_mode": "Supabase"`).

## Deploy on Render (single service)

1. Push your project to GitHub (make sure `.env` is not committed).
2. On Render, create **one Web Service** (`Python 3`):
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python start.py`
3. Add these **Environment Variables** on Render:
   - `DATABASE_URL` = your Supabase Session/Transaction Pooler URI
   - `FLASK_SECRET_KEY` = any random secret string

## Demo accounts

| Role | Username | Password |
|---|---|---|
| Admin | administrator | admin12345 |
| Event Manager | headmanager | hmanager123 |
| Ticket Officer | ticket_admin | ticket1234 |
| Customer | james00 | customer123 |