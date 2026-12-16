"""HTTP client that connects the Flask frontend to the FastAPI backend."""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").strip().rstrip("/")
if API_BASE_URL and not API_BASE_URL.startswith(("http://", "https://")):
    API_BASE_URL = f"https://{API_BASE_URL}"
REQUEST_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))


class BackendUnavailableError(Exception):
    """Raised when the FastAPI server cannot be reached."""


class ApiError(Exception):
    """Raised when the FastAPI server returns a validation or business error."""

    def __init__(self, detail, status_code=400):
        super().__init__(detail)
        self.status_code = status_code


def _request(method, path, **kwargs):
    """Send an HTTP request to FastAPI and return parsed JSON (or None on 404)."""
    url = f"{API_BASE_URL}{path}"
    try:
        response = requests.request(method, url, timeout=REQUEST_TIMEOUT, **kwargs)
    except requests.RequestException as exc:
        raise BackendUnavailableError(
            f"Cannot reach FastAPI backend at {API_BASE_URL}. "
            "Make sure uvicorn is running."
        ) from exc

    if response.status_code == 404:
        return None

    if response.status_code >= 400:
        detail = f"Backend error ({response.status_code})."
        try:
            body = response.json()
            if isinstance(body, dict) and "detail" in body:
                detail = str(body["detail"])
        except ValueError:
            if response.text:
                detail = response.text[:200]
        raise ApiError(detail, status_code=response.status_code)

    return response.json()


# ------------------------------------------------------------------
# Helpers to map SQL column names -> Flask template field names
# ------------------------------------------------------------------

def _map_role(row):
    return {"id": row["role_id"], "nom": row["role_name"]}


def _map_user(row):
    return {
        "id": row["user_id"],
        "username": row["username"],
        "nom_complet": row.get("full_name") or row["username"],
        "email": row.get("email") or "",
        "role_id": row["role_id"],
        "role": row.get("role_name", "Unknown"),
    }


def _map_festival(row):
    return {
        "id": row["festival_id"],
        "nom": row["festival_name"],
        "lieu": row.get("location") or "",
        "date_debut": str(row.get("start_date") or "")[:10],
        "date_fin": str(row.get("end_date") or "")[:10],
    }


def _map_artist(row):
    return {
        "id": row["artist_id"],
        "nom": row["artist_name"],
        "genre": row.get("genre") or "",
        "pays": row.get("country") or "",
    }


def _map_concert(row):
    raw_dt = str(row.get("concert_date") or "")
    return {
        "id": row["concert_id"],
        "festival_id": row["festival_id"],
        "titre": row["concert_name"],
        "date": raw_dt[:10],
        "heure": raw_dt[11:16] if len(raw_dt) >= 16 else "00:00",
        "salle": row.get("venue") or "",
        "festival_nom": row.get("festival_name", "Festival deleted"),
        "artistes": row.get("artists", []),
    }


def _map_ticket(row):
    return {
        "id": row["ticket_id"],
        "concert_id": row["concert_id"],
        "client_nom": row.get("customer_name") or "",
        "type_ticket": row.get("ticket_type") or "",
        "prix": float(row.get("price") or 0),
        "date_achat": str(row.get("purchase_date") or "")[:10],
        "concert_titre": row.get("concert_name", "Concert deleted"),
        "festival_nom": row.get("festival_name", "Festival deleted"),
    }


# ------------------------------------------------------------------
# AUTH & ROLES
# ------------------------------------------------------------------

def authenticate_user(username, password):
    try:
        result = _request(
            "POST",
            "/auth/login",
            json={"username": username, "password": password},
        )
        return _map_user(result["user"]) if result else None
    except ApiError as exc:
        if exc.status_code == 401:
            return None
        raise


def get_roles():
    rows = _request("GET", "/roles") or []
    return [_map_role(r) for r in rows]


def get_role_by_id(role_id):
    return next((r for r in get_roles() if r["id"] == role_id), None)


# ------------------------------------------------------------------
# USERS
# ------------------------------------------------------------------

def get_users():
    rows = _request("GET", "/users") or []
    return [_map_user(u) for u in rows]


def get_user_by_id(user_id):
    row = _request("GET", f"/users/{user_id}")
    return _map_user(row) if row else None


def get_user_by_username(username):
    return next((u for u in get_users() if u["username"] == username), None)


def add_user(username, password, nom_complet, email, role_id):
    row = _request(
        "POST",
        "/users",
        json={
            "username": username,
            "password": password,
            "full_name": nom_complet,
            "email": email,
            "role_id": role_id,
        },
    )
    return _map_user(row)


def update_user(user_id, username, password, nom_complet, email, role_id):
    row = _request(
        "PUT",
        f"/users/{user_id}",
        json={
            "username": username,
            "password": password or "",
            "full_name": nom_complet,
            "email": email,
            "role_id": role_id,
        },
    )
    return _map_user(row) if row else None


def delete_user(user_id):
    return _request("DELETE", f"/users/{user_id}") is not None


# ------------------------------------------------------------------
# FESTIVALS
# ------------------------------------------------------------------

def get_festivals():
    rows = _request("GET", "/festivals") or []
    return [_map_festival(f) for f in rows]


def get_festival_by_id(festival_id):
    row = _request("GET", f"/festivals/{festival_id}")
    return _map_festival(row) if row else None


def add_festival(nom, lieu, date_debut, date_fin):
    row = _request(
        "POST",
        "/festivals",
        json={
            "festival_name": nom,
            "location": lieu,
            "start_date": date_debut,
            "end_date": date_fin,
        },
    )
    return _map_festival(row)


def update_festival(festival_id, nom, lieu, date_debut, date_fin):
    row = _request(
        "PUT",
        f"/festivals/{festival_id}",
        json={
            "festival_name": nom,
            "location": lieu,
            "start_date": date_debut,
            "end_date": date_fin,
        },
    )
    return _map_festival(row) if row else None


def delete_festival(festival_id):
    return _request("DELETE", f"/festivals/{festival_id}") is not None


# ------------------------------------------------------------------
# ARTISTS
# ------------------------------------------------------------------

def get_artists():
    rows = _request("GET", "/artists") or []
    return [_map_artist(a) for a in rows]


def get_artist_by_id(artist_id):
    row = _request("GET", f"/artists/{artist_id}")
    return _map_artist(row) if row else None


def add_artist(nom, genre, pays):
    row = _request(
        "POST",
        "/artists",
        json={"artist_name": nom, "genre": genre, "country": pays},
    )
    return _map_artist(row)


def update_artist(artist_id, nom, genre, pays):
    row = _request(
        "PUT",
        f"/artists/{artist_id}",
        json={"artist_name": nom, "genre": genre, "country": pays},
    )
    return _map_artist(row) if row else None


def delete_artist(artist_id):
    return _request("DELETE", f"/artists/{artist_id}") is not None


# ------------------------------------------------------------------
# CONCERTS
# ------------------------------------------------------------------

def get_concerts():
    rows = _request("GET", "/concerts") or []
    return [_map_concert(c) for c in rows]


def get_concert_by_id(concert_id):
    row = _request("GET", f"/concerts/{concert_id}")
    return _map_concert(row) if row else None


def add_concert(festival_id, titre, concert_date, heure, salle, artist_ids):
    row = _request(
        "POST",
        "/concerts",
        json={
            "festival_id": festival_id,
            "concert_name": titre,
            "concert_date": f"{concert_date}T{heure}:00",
            "venue": salle,
            "artist_ids": [int(aid) for aid in artist_ids],
        },
    )
    return _map_concert(row)


def update_concert(concert_id, festival_id, titre, concert_date, heure, salle, artist_ids):
    row = _request(
        "PUT",
        f"/concerts/{concert_id}",
        json={
            "festival_id": festival_id,
            "concert_name": titre,
            "concert_date": f"{concert_date}T{heure}:00",
            "venue": salle,
            "artist_ids": [int(aid) for aid in artist_ids],
        },
    )
    return _map_concert(row) if row else None


def delete_concert(concert_id):
    return _request("DELETE", f"/concerts/{concert_id}") is not None


# ------------------------------------------------------------------
# TICKETS & REPORTS
# ------------------------------------------------------------------

def get_tickets(concert_id=None, customer_name=None):
    params = {}
    if concert_id is not None:
        params["concert_id"] = concert_id
    if customer_name is not None:
        params["customer_name"] = customer_name
    rows = _request("GET", "/tickets", params=params) or []
    return [_map_ticket(t) for t in rows]


def add_ticket(concert_id, customer_name, type_ticket, prix, date_achat=None):
    row = _request(
        "POST",
        "/tickets",
        json={
            "concert_id": concert_id,
            "customer_name": customer_name,
            "ticket_type": type_ticket,
            "price": prix,
        },
    )
    return _map_ticket(row)


def delete_ticket(ticket_id):
    return _request("DELETE", f"/tickets/{ticket_id}") is not None


def get_reports():
    raw = _request("GET", "/reports")
    return {
        "total_tickets": raw["total_tickets"],
        "revenus_totaux": raw["revenus_totaux"],
        "prix_moyen": raw.get("prix_moyen", 0.0),
        "rapport_concerts": [
            {
                "concert": _map_concert(item["concert"]),
                "festival": item["festival"],
                "nombre_tickets": item["nombre_tickets"],
                "revenus": item["revenus"],
                "prix_moyen": item.get("prix_moyen", 0.0),
            }
            for item in raw["rapport_concerts"]
        ],
        "rapport_festivals": [
            {
                "festival": _map_festival(item["festival"]),
                "nombre_concerts": item["nombre_concerts"],
                "nombre_tickets": item["nombre_tickets"],
                "revenus": item["revenus"],
            }
            for item in raw["rapport_festivals"]
        ],
        "rapport_types_tickets": raw.get("rapport_types_tickets", []),
        "concerts_au_dessus_moyenne": raw.get("concerts_au_dessus_moyenne", []),
        "rapport_artistes": raw.get("rapport_artistes", []),
        "audit_logs": raw.get("audit_logs", []),
    }
