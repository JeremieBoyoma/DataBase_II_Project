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
- `templates/`: Jinja2 pages (do not open them directly, they need the Flask server)
- `static/style.css`: custom styles
- `run.bat`: one-click launcher for Windows