# Stage & Sounds — FastAPI Backend

A simple, beginner-friendly FastAPI backend with real PostgreSQL SQL queries (`psycopg`).

## Folder Structure

- `backend/main.py`: FastAPI REST endpoints (`/auth/login`, `/festivals`, `/concerts`, `/artists`, `/tickets`, `/users`, `/roles`, `/reports`).
- `backend/schemas.py`: Pydantic models that validate incoming JSON data.
- `backend/database.py`: Raw SQL queries (`SELECT`, `JOIN`, `INSERT`, `UPDATE`, `DELETE`, `COUNT`, `SUM`, `GROUP BY`) using `psycopg`, with a demo in-memory fallback when `DATABASE_URL` is empty.
- `backend/schema.sql`: PostgreSQL tables and seed data for Supabase.

## How to Run Locally

From the project root folder:

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

Open **http://127.0.0.1:8000/docs** to test every endpoint visually with Swagger UI.

## How to Connect Supabase PostgreSQL

1. Create a project in [Supabase](https://supabase.com).
2. Open the **SQL Editor** in Supabase, paste `backend/schema.sql`, and click **Run**.
3. Click **Connect** at the top of your Supabase dashboard → choose **Session pooler** (works on both local Wi-Fi and Render) → copy the URI into `DATABASE_URL` in your `.env` file and replace `[YOUR-PASSWORD]` with your database password.
4. Restart `uvicorn backend.main:app --reload --port 8000`. Visit `GET /` — `database_mode` will show `"Supabase"`.
