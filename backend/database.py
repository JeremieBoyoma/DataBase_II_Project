"""PostgreSQL database layer with real SQL queries for Stage & Sounds (musicfestivaldb).

How it works:
- Reads DATABASE_URL from .env (in the project root or backend/).
- When DATABASE_URL is set, every function executes real parameterized SQL
  queries against your Supabase PostgreSQL database using psycopg.
- When DATABASE_URL is empty, it falls back to in-memory demo data so the
  app still runs for local testing.
"""

from copy import deepcopy
import os
from dotenv import load_dotenv

load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

if DATABASE_URL:
    import psycopg
    from psycopg.rows import dict_row


def _get_connection():
    """Open a PostgreSQL connection returning rows as Python dictionaries."""
    kwargs = {"row_factory": dict_row, "prepare_threshold": None}
    if "supabase" in DATABASE_URL and "sslmode=" not in DATABASE_URL:
        kwargs["sslmode"] = "require"
    return psycopg.connect(DATABASE_URL, **kwargs)


def is_supabase_connected():
    return bool(DATABASE_URL)


# ------------------------------------------------------------------
# Demo data (used only when DATABASE_URL is not set)
# ------------------------------------------------------------------

ROLES = [
    {"role_id": 1, "role_name": "Admin"},
    {"role_id": 2, "role_name": "Event Manager"},
    {"role_id": 3, "role_name": "Ticket Officer"},
    {"role_id": 4, "role_name": "Customer"},
]

USERS = [
    {"user_id": 101, "username": "administrator", "password": "admin12345",
     "full_name": "Sarah Wellington", "email": "sarah@festival.com", "role_id": 1},
    {"user_id": 102, "username": "headmanager", "password": "hmanager123",
     "full_name": "Michael Timwoods", "email": "michael@festival.com", "role_id": 2},
    {"user_id": 103, "username": "ticket_admin", "password": "ticket1234",
     "full_name": "Tyson Fury", "email": "emma@festival.com", "role_id": 3},
    {"user_id": 104, "username": "james00", "password": "customer123",
     "full_name": "James Smith", "email": "james@gmail.com", "role_id": 4},
    {"user_id": 106, "username": "oliviaT", "password": "customer123",
     "full_name": "Olivia Taylor", "email": "olivia@gmail.com", "role_id": 4},
    {"user_id": 107, "username": "Tayskippp", "password": "customer123",
     "full_name": "Tay Skipp", "email": "skippp@gmail.com", "role_id": 4},
    {"user_id": 108, "username": "KingT07", "password": "customer123",
     "full_name": "Tomi King", "email": "kingT@gmail.com", "role_id": 4},
    {"user_id": 109, "username": "Emi_white", "password": "customer123",
     "full_name": "Emily White", "email": "Emily@gmail.com", "role_id": 4},
    {"user_id": 110, "username": "GreenN", "password": "customer123",
     "full_name": "Noah Green", "email": "Green@gmail.com", "role_id": 4},
    {"user_id": 111, "username": "deleali01", "password": "customer123",
     "full_name": "Dele Ali", "email": "alidele@gmail.com", "role_id": 4},
    {"user_id": 112, "username": "Sophia04", "password": "customer123",
     "full_name": "Sophia Clark", "email": "Sclark@gmail.com", "role_id": 4},
]

FESTIVALS = [
    {"festival_id": 1, "festival_name": "Summer Beats Festival", "location": "Miami",
     "start_date": "2026-06-12", "end_date": "2026-06-14"},
    {"festival_id": 2, "festival_name": "Rock Nation Live", "location": "Los Angeles",
     "start_date": "2026-07-20", "end_date": "2026-07-22"},
    {"festival_id": 3, "festival_name": "Jazz in the Park", "location": "Chicago",
     "start_date": "2026-08-05", "end_date": "2026-08-06"},
    {"festival_id": 4, "festival_name": "Afro Nation", "location": "Portugal",
     "start_date": "2026-10-29", "end_date": "2026-11-01"},
    {"festival_id": 5, "festival_name": "Detty December", "location": "Nigeria",
     "start_date": "2026-12-20", "end_date": "2026-12-24"},
]

ARTISTS = [
    {"artist_id": 301, "artist_name": "Taylor Swift", "genre": "Pop", "country": "USA"},
    {"artist_id": 302, "artist_name": "Electric Pulse", "genre": "EDM", "country": "UK"},
    {"artist_id": 303, "artist_name": "The Rockers", "genre": "Rock", "country": "USA"},
    {"artist_id": 304, "artist_name": "Jazz Masters", "genre": "Jazz", "country": "Canada"},
    {"artist_id": 305, "artist_name": "Wizkid", "genre": "Afrobeats", "country": "Nigeria"},
]

CONCERTS = [
    {"concert_id": 201, "festival_id": 1, "concert_name": "Opening Night Concert",
     "venue": "Madison Arena", "concert_date": "2026-06-12 18:00:00"},
    {"concert_id": 202, "festival_id": 1, "concert_name": "Summer Pop Show",
     "venue": "Madison Arena", "concert_date": "2026-06-13 19:00:00"},
    {"concert_id": 203, "festival_id": 2, "concert_name": "Rock Legends Concert",
     "venue": "Sunset Stadium", "concert_date": "2026-07-20 20:00:00"},
    {"concert_id": 204, "festival_id": 3, "concert_name": "Evening Jazz Session",
     "venue": "Chicago Park Hall", "concert_date": "2026-08-05 19:30:00"},
    {"concert_id": 205, "festival_id": 4, "concert_name": "AfroPOP Night",
     "venue": "Casa da Musica", "concert_date": "2026-10-29 21:00:00"},
    {"concert_id": 206, "festival_id": 5, "concert_name": "December Nights",
     "venue": "T B Square", "concert_date": "2026-12-20 21:00:00"},
]

CONCERT_ARTISTS = [
    {"concert_artist_id": 1, "concert_id": 201, "artist_id": 301, "performance_time": "2026-06-12 18:30:00"},
    {"concert_artist_id": 2, "concert_id": 202, "artist_id": 301, "performance_time": "2026-06-13 19:30:00"},
    {"concert_artist_id": 3, "concert_id": 203, "artist_id": 303, "performance_time": "2026-07-20 20:15:00"},
    {"concert_artist_id": 4, "concert_id": 204, "artist_id": 304, "performance_time": "2026-08-05 19:45:00"},
    {"concert_artist_id": 5, "concert_id": 205, "artist_id": 302, "performance_time": "2026-10-29 21:15:00"},
    {"concert_artist_id": 6, "concert_id": 206, "artist_id": 305, "performance_time": "2026-12-20 22:00:00"},
]

TICKETS = [
    {"ticket_id": 5001, "concert_id": 201, "customer_name": "James Smith",
     "ticket_type": "VIP", "price": 150.00, "purchase_date": "2026-05-10"},
    {"ticket_id": 5002, "concert_id": 201, "customer_name": "Olivia Taylor",
     "ticket_type": "Regular", "price": 75.00, "purchase_date": "2026-05-12"},
    {"ticket_id": 5003, "concert_id": 202, "customer_name": "Tay Skipp",
     "ticket_type": "VIP", "price": 150.00, "purchase_date": "2026-05-18"},
    {"ticket_id": 5004, "concert_id": 203, "customer_name": "Emily White",
     "ticket_type": "Regular", "price": 85.00, "purchase_date": "2026-06-22"},
    {"ticket_id": 5005, "concert_id": 203, "customer_name": "Emily White",
     "ticket_type": "Regular", "price": 85.00, "purchase_date": "2026-06-22"},
    {"ticket_id": 5006, "concert_id": 204, "customer_name": "Noah Green",
     "ticket_type": "Regular", "price": 70.00, "purchase_date": "2026-07-01"},
    {"ticket_id": 5007, "concert_id": 205, "customer_name": "Sophia Clark",
     "ticket_type": "VIP", "price": 180.00, "purchase_date": "2026-08-20"},
    {"ticket_id": 5008, "concert_id": 206, "customer_name": "Dele Ali",
     "ticket_type": "Regular", "price": 95.00, "purchase_date": "2026-08-23"},
    {"ticket_id": 5009, "concert_id": 206, "customer_name": "Tomi King",
     "ticket_type": "Regular", "price": 95.00, "purchase_date": "2026-10-16"},
]

TICKET_AUDIT_LOG = []


def _next_id(rows, pk_name):
    return max((row[pk_name] for row in rows), default=0) + 1


def _find_by_pk(rows, pk_name, value):
    return next((row for row in rows if row[pk_name] == value), None)


def _attach_role_name(user_row, roles_by_id):
    safe_user = {k: v for k, v in user_row.items() if k != "password"}
    safe_user["role_name"] = roles_by_id.get(safe_user["role_id"], "Unknown")
    return safe_user


# ------------------------------------------------------------------
# ROLES
# ------------------------------------------------------------------

def get_roles():
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                "SELECT role_id, role_name FROM roles ORDER BY role_id"
            ).fetchall()
    return deepcopy(ROLES)


def get_role_by_id(role_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                "SELECT role_id, role_name FROM roles WHERE role_id = %s",
                (role_id,),
            ).fetchone()
    role = _find_by_pk(ROLES, "role_id", role_id)
    return deepcopy(role) if role else None


# ------------------------------------------------------------------
# USERS
# ------------------------------------------------------------------

_USER_SELECT_SQL = """
    SELECT u.user_id, u.username, u.full_name, u.email, u.role_id,
           COALESCE(r.role_name, 'Unknown') AS role_name
    FROM users u
    LEFT JOIN roles r ON u.role_id = r.role_id
"""


def get_users():
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(f"{_USER_SELECT_SQL} ORDER BY u.user_id").fetchall()
    roles_by_id = {role["role_id"]: role["role_name"] for role in ROLES}
    return [_attach_role_name(user, roles_by_id) for user in USERS]


def get_user_by_id(user_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                f"{_USER_SELECT_SQL} WHERE u.user_id = %s",
                (user_id,),
            ).fetchone()
    roles_by_id = {role["role_id"]: role["role_name"] for role in ROLES}
    user = _find_by_pk(USERS, "user_id", user_id)
    return _attach_role_name(user, roles_by_id) if user else None


def get_user_by_username(username):
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                f"{_USER_SELECT_SQL} WHERE u.username = %s",
                (username,),
            ).fetchone()
    roles_by_id = {role["role_id"]: role["role_name"] for role in ROLES}
    user = next((u for u in USERS if u["username"] == username), None)
    return _attach_role_name(user, roles_by_id) if user else None


def authenticate_user(username, password):
    if DATABASE_URL:
        with _get_connection() as conn:
            row = conn.execute(
                "SELECT user_id FROM users WHERE username = %s AND password = %s",
                (username, password),
            ).fetchone()
        return get_user_by_id(row["user_id"]) if row else None

    user = next(
        (u for u in USERS if u["username"] == username and u["password"] == password),
        None,
    )
    return get_user_by_id(user["user_id"]) if user else None


def add_user(username, password, full_name, email, role_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            created = conn.execute(
                """
                INSERT INTO users (username, password, full_name, email, role_id)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING user_id
                """,
                (username, password, full_name, email, role_id),
            ).fetchone()
        return get_user_by_id(created["user_id"])

    user = {
        "user_id": _next_id(USERS, "user_id"),
        "username": username,
        "password": password,
        "full_name": full_name,
        "email": email,
        "role_id": role_id,
    }
    USERS.append(user)
    return get_user_by_id(user["user_id"])


def update_user(user_id, username, password, full_name, email, role_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            if password:
                updated = conn.execute(
                    """
                    UPDATE users
                    SET username = %s, password = %s, full_name = %s, email = %s, role_id = %s
                    WHERE user_id = %s
                    RETURNING user_id
                    """,
                    (username, password, full_name, email, role_id, user_id),
                ).fetchone()
            else:
                updated = conn.execute(
                    """
                    UPDATE users
                    SET username = %s, full_name = %s, email = %s, role_id = %s
                    WHERE user_id = %s
                    RETURNING user_id
                    """,
                    (username, full_name, email, role_id, user_id),
                ).fetchone()
        return get_user_by_id(updated["user_id"]) if updated else None

    user = _find_by_pk(USERS, "user_id", user_id)
    if not user:
        return None
    user.update({
        "username": username,
        "full_name": full_name,
        "email": email,
        "role_id": role_id,
    })
    if password:
        user["password"] = password
    return get_user_by_id(user_id)


def delete_user(user_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            deleted = conn.execute(
                "DELETE FROM users WHERE user_id = %s RETURNING user_id",
                (user_id,),
            ).fetchone()
        return deleted is not None

    global USERS
    before = len(USERS)
    USERS = [u for u in USERS if u["user_id"] != user_id]
    return len(USERS) < before


# ------------------------------------------------------------------
# FESTIVALS
# ------------------------------------------------------------------

def get_festivals():
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                """
                SELECT festival_id, festival_name, location, start_date, end_date
                FROM festivals
                ORDER BY festival_id
                """
            ).fetchall()
    return deepcopy(FESTIVALS)


def get_festival_by_id(festival_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                """
                SELECT festival_id, festival_name, location, start_date, end_date
                FROM festivals
                WHERE festival_id = %s
                """,
                (festival_id,),
            ).fetchone()
    festival = _find_by_pk(FESTIVALS, "festival_id", festival_id)
    return deepcopy(festival) if festival else None


def add_festival(festival_name, location, start_date, end_date):
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                """
                INSERT INTO festivals (festival_name, location, start_date, end_date)
                VALUES (%s, %s, %s, %s)
                RETURNING festival_id, festival_name, location, start_date, end_date
                """,
                (festival_name, location, str(start_date), str(end_date)),
            ).fetchone()

    festival = {
        "festival_id": _next_id(FESTIVALS, "festival_id"),
        "festival_name": festival_name,
        "location": location,
        "start_date": str(start_date),
        "end_date": str(end_date),
    }
    FESTIVALS.append(festival)
    return deepcopy(festival)


def update_festival(festival_id, festival_name, location, start_date, end_date):
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                """
                UPDATE festivals
                SET festival_name = %s, location = %s, start_date = %s, end_date = %s
                WHERE festival_id = %s
                RETURNING festival_id, festival_name, location, start_date, end_date
                """,
                (festival_name, location, str(start_date), str(end_date), festival_id),
            ).fetchone()

    festival = _find_by_pk(FESTIVALS, "festival_id", festival_id)
    if not festival:
        return None
    festival.update({
        "festival_name": festival_name,
        "location": location,
        "start_date": str(start_date),
        "end_date": str(end_date),
    })
    return deepcopy(festival)


def delete_festival(festival_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            exists = conn.execute(
                "SELECT 1 FROM festivals WHERE festival_id = %s",
                (festival_id,),
            ).fetchone()
            if not exists:
                return False
            conn.execute("CALL delete_festival_cascade(%s::integer)", (festival_id,))
        return True

    global FESTIVALS, CONCERTS, CONCERT_ARTISTS, TICKETS
    if not _find_by_pk(FESTIVALS, "festival_id", festival_id):
        return False
    concert_ids = {c["concert_id"] for c in CONCERTS if c["festival_id"] == festival_id}
    FESTIVALS = [f for f in FESTIVALS if f["festival_id"] != festival_id]
    CONCERTS = [c for c in CONCERTS if c["concert_id"] not in concert_ids]
    CONCERT_ARTISTS = [link for link in CONCERT_ARTISTS if link["concert_id"] not in concert_ids]
    TICKETS = [t for t in TICKETS if t["concert_id"] not in concert_ids]
    return True


# ------------------------------------------------------------------
# ARTISTS
# ------------------------------------------------------------------

def get_artists():
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                """
                SELECT artist_id, artist_name, genre, country
                FROM artists
                ORDER BY artist_id
                """
            ).fetchall()
    return deepcopy(ARTISTS)


def get_artist_by_id(artist_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                """
                SELECT artist_id, artist_name, genre, country
                FROM artists
                WHERE artist_id = %s
                """,
                (artist_id,),
            ).fetchone()
    artist = _find_by_pk(ARTISTS, "artist_id", artist_id)
    return deepcopy(artist) if artist else None


def add_artist(artist_name, genre, country):
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                """
                INSERT INTO artists (artist_name, genre, country)
                VALUES (%s, %s, %s)
                RETURNING artist_id, artist_name, genre, country
                """,
                (artist_name, genre, country),
            ).fetchone()

    artist = {
        "artist_id": _next_id(ARTISTS, "artist_id"),
        "artist_name": artist_name,
        "genre": genre,
        "country": country,
    }
    ARTISTS.append(artist)
    return deepcopy(artist)


def update_artist(artist_id, artist_name, genre, country):
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                """
                UPDATE artists
                SET artist_name = %s, genre = %s, country = %s
                WHERE artist_id = %s
                RETURNING artist_id, artist_name, genre, country
                """,
                (artist_name, genre, country, artist_id),
            ).fetchone()

    artist = _find_by_pk(ARTISTS, "artist_id", artist_id)
    if not artist:
        return None
    artist.update({"artist_name": artist_name, "genre": genre, "country": country})
    return deepcopy(artist)


def delete_artist(artist_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            with conn.transaction():
                conn.execute(
                    "DELETE FROM concert_artists WHERE artist_id = %s",
                    (artist_id,),
                )
                deleted = conn.execute(
                    "DELETE FROM artists WHERE artist_id = %s RETURNING artist_id",
                    (artist_id,),
                ).fetchone()
        return deleted is not None

    global ARTISTS, CONCERT_ARTISTS
    if not _find_by_pk(ARTISTS, "artist_id", artist_id):
        return False
    ARTISTS = [a for a in ARTISTS if a["artist_id"] != artist_id]
    CONCERT_ARTISTS = [link for link in CONCERT_ARTISTS if link["artist_id"] != artist_id]
    return True


# ------------------------------------------------------------------
# CONCERTS
# ------------------------------------------------------------------

_CONCERT_SELECT_SQL = """
    SELECT c.concert_id, c.festival_id, c.concert_name, c.concert_date, c.venue,
           COALESCE(f.festival_name, 'Festival deleted') AS festival_name,
           COALESCE(
               ARRAY_AGG(a.artist_name ORDER BY ca.concert_artist_id)
               FILTER (WHERE a.artist_name IS NOT NULL),
               '{}'
           ) AS artists
    FROM concerts c
    LEFT JOIN festivals f ON c.festival_id = f.festival_id
    LEFT JOIN concert_artists ca ON c.concert_id = ca.concert_id
    LEFT JOIN artists a ON ca.artist_id = a.artist_id
"""


def get_concerts():
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                f"""
                {_CONCERT_SELECT_SQL}
                GROUP BY c.concert_id, f.festival_name
                ORDER BY c.concert_id
                """
            ).fetchall()

    festivals = {f["festival_id"]: f["festival_name"] for f in FESTIVALS}
    artists = {a["artist_id"]: a["artist_name"] for a in ARTISTS}
    results = []
    for concert in CONCERTS:
        item = dict(concert)
        item["festival_name"] = festivals.get(concert["festival_id"], "Festival deleted")
        artist_ids = [
            link["artist_id"]
            for link in CONCERT_ARTISTS
            if link["concert_id"] == concert["concert_id"]
        ]
        item["artists"] = [artists[aid] for aid in artist_ids if aid in artists]
        results.append(item)
    return results


def get_concert_by_id(concert_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                f"""
                {_CONCERT_SELECT_SQL}
                WHERE c.concert_id = %s
                GROUP BY c.concert_id, f.festival_name
                """,
                (concert_id,),
            ).fetchone()
    return next((c for c in get_concerts() if c["concert_id"] == concert_id), None)


def _save_concert_artists_sql(conn, concert_id, artist_ids, performance_time):
    conn.execute("DELETE FROM concert_artists WHERE concert_id = %s", (concert_id,))
    for artist_id in dict.fromkeys(artist_ids):
        conn.execute(
            """
            INSERT INTO concert_artists (concert_id, artist_id, performance_time)
            VALUES (%s, %s, %s)
            """,
            (concert_id, artist_id, performance_time),
        )


def add_concert(festival_id, concert_name, concert_date, venue, artist_ids):
    timestamp_str = str(concert_date).replace("T", " ")
    if DATABASE_URL:
        with _get_connection() as conn:
            with conn.transaction():
                created = conn.execute(
                    """
                    INSERT INTO concerts (festival_id, concert_name, concert_date, venue)
                    VALUES (%s, %s, %s, %s)
                    RETURNING concert_id
                    """,
                    (festival_id, concert_name, timestamp_str, venue),
                ).fetchone()
                _save_concert_artists_sql(conn, created["concert_id"], artist_ids, timestamp_str)
        return get_concert_by_id(created["concert_id"])

    global CONCERT_ARTISTS
    concert = {
        "concert_id": _next_id(CONCERTS, "concert_id"),
        "festival_id": festival_id,
        "concert_name": concert_name,
        "concert_date": timestamp_str,
        "venue": venue,
    }
    CONCERTS.append(concert)
    valid_ids = {artist["artist_id"] for artist in ARTISTS}
    for aid in dict.fromkeys(artist_ids):
        if aid in valid_ids:
            CONCERT_ARTISTS.append({
                "concert_artist_id": _next_id(CONCERT_ARTISTS, "concert_artist_id"),
                "concert_id": concert["concert_id"],
                "artist_id": aid,
                "performance_time": timestamp_str,
            })
    return get_concert_by_id(concert["concert_id"])


def update_concert(concert_id, festival_id, concert_name, concert_date, venue, artist_ids):
    timestamp_str = str(concert_date).replace("T", " ")
    if DATABASE_URL:
        with _get_connection() as conn:
            with conn.transaction():
                updated = conn.execute(
                    """
                    UPDATE concerts
                    SET festival_id = %s, concert_name = %s, concert_date = %s, venue = %s
                    WHERE concert_id = %s
                    RETURNING concert_id
                    """,
                    (festival_id, concert_name, timestamp_str, venue, concert_id),
                ).fetchone()
                if not updated:
                    return None
                _save_concert_artists_sql(conn, concert_id, artist_ids, timestamp_str)
        return get_concert_by_id(concert_id)

    global CONCERT_ARTISTS
    concert = _find_by_pk(CONCERTS, "concert_id", concert_id)
    if not concert:
        return None
    concert.update({
        "festival_id": festival_id,
        "concert_name": concert_name,
        "concert_date": timestamp_str,
        "venue": venue,
    })
    CONCERT_ARTISTS = [link for link in CONCERT_ARTISTS if link["concert_id"] != concert_id]
    valid_ids = {artist["artist_id"] for artist in ARTISTS}
    for aid in dict.fromkeys(artist_ids):
        if aid in valid_ids:
            CONCERT_ARTISTS.append({
                "concert_artist_id": _next_id(CONCERT_ARTISTS, "concert_artist_id"),
                "concert_id": concert_id,
                "artist_id": aid,
                "performance_time": timestamp_str,
            })
    return get_concert_by_id(concert_id)


def delete_concert(concert_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            exists = conn.execute(
                "SELECT 1 FROM concerts WHERE concert_id = %s",
                (concert_id,),
            ).fetchone()
            if not exists:
                return False
            conn.execute("CALL delete_concert_cascade(%s::integer)", (concert_id,))
        return True

    global CONCERTS, CONCERT_ARTISTS, TICKETS
    if not _find_by_pk(CONCERTS, "concert_id", concert_id):
        return False
    CONCERTS = [c for c in CONCERTS if c["concert_id"] != concert_id]
    CONCERT_ARTISTS = [link for link in CONCERT_ARTISTS if link["concert_id"] != concert_id]
    TICKETS = [t for t in TICKETS if t["concert_id"] != concert_id]
    return True


# ------------------------------------------------------------------
# TICKETS
# ------------------------------------------------------------------

_TICKET_SELECT_SQL = """
    SELECT t.ticket_id, t.concert_id, t.customer_name, t.ticket_type,
           t.price::float AS price, t.purchase_date,
           COALESCE(c.concert_name, 'Concert deleted') AS concert_name,
           COALESCE(f.festival_name, 'Festival deleted') AS festival_name
    FROM tickets t
    LEFT JOIN concerts c ON t.concert_id = c.concert_id
    LEFT JOIN festivals f ON c.festival_id = f.festival_id
"""


def get_tickets():
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(f"{_TICKET_SELECT_SQL} ORDER BY t.ticket_id").fetchall()

    concerts = {c["concert_id"]: c for c in get_concerts()}
    results = []
    for ticket in TICKETS:
        item = dict(ticket)
        item["price"] = float(item["price"])
        concert = concerts.get(ticket["concert_id"])
        item["concert_name"] = concert["concert_name"] if concert else "Concert deleted"
        item["festival_name"] = concert["festival_name"] if concert else "Festival deleted"
        results.append(item)
    return results


def get_ticket_by_id(ticket_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                f"{_TICKET_SELECT_SQL} WHERE t.ticket_id = %s",
                (ticket_id,),
            ).fetchone()
    return next((t for t in get_tickets() if t["ticket_id"] == ticket_id), None)


def add_ticket(concert_id, customer_name, ticket_type, price, purchase_date):
    if DATABASE_URL:
        with _get_connection() as conn:
            created = conn.execute(
                "SELECT sell_ticket(%s::integer, %s::varchar, %s::varchar, %s::numeric, %s::date) AS ticket_id",
                (concert_id, customer_name, ticket_type, price, str(purchase_date)),
            ).fetchone()
        return get_ticket_by_id(created["ticket_id"])

    ticket = {
        "ticket_id": _next_id(TICKETS, "ticket_id"),
        "concert_id": concert_id,
        "customer_name": customer_name,
        "ticket_type": ticket_type,
        "price": float(price),
        "purchase_date": str(purchase_date),
    }
    TICKETS.append(ticket)
    TICKET_AUDIT_LOG.append({
        "audit_id": _next_id(TICKET_AUDIT_LOG, "audit_id"),
        "ticket_id": ticket["ticket_id"],
        "concert_id": concert_id,
        "customer_name": customer_name,
        "action": "SOLD",
        "price": float(price),
        "changed_at": str(purchase_date),
    })
    return get_ticket_by_id(ticket["ticket_id"])


def delete_ticket(ticket_id):
    if DATABASE_URL:
        with _get_connection() as conn:
            deleted = conn.execute(
                "DELETE FROM tickets WHERE ticket_id = %s RETURNING ticket_id",
                (ticket_id,),
            ).fetchone()
        return deleted is not None

    global TICKETS
    target = _find_by_pk(TICKETS, "ticket_id", ticket_id)
    if not target:
        return False
    TICKETS = [t for t in TICKETS if t["ticket_id"] != ticket_id]
    TICKET_AUDIT_LOG.append({
        "audit_id": _next_id(TICKET_AUDIT_LOG, "audit_id"),
        "ticket_id": target["ticket_id"],
        "concert_id": target["concert_id"],
        "customer_name": target["customer_name"],
        "action": "DELETED",
        "price": float(target["price"]),
        "changed_at": str(target["purchase_date"]),
    })
    return True


# ------------------------------------------------------------------
# REPORTS (SQL AGGREGATIONS)
# ------------------------------------------------------------------

def get_reports():
    if DATABASE_URL:
        with _get_connection() as conn:
            # Query 1: Overall ticket KPIs (COUNT, SUM, AVG)
            totals = conn.execute(
                """
                SELECT COUNT(*)::int AS total_tickets,
                       COALESCE(SUM(price), 0)::float AS revenus_totaux,
                       COALESCE(AVG(price), 0)::float AS prix_moyen
                FROM tickets
                """
            ).fetchone()

            # Query 2: Sales, revenue, and average price by concert (LEFT JOIN + GROUP BY + ORDER BY)
            concert_rows = conn.execute(
                """
                SELECT c.concert_id, c.festival_id, c.concert_name, c.concert_date, c.venue,
                       COALESCE(f.festival_name, 'Festival deleted') AS festival,
                       COUNT(t.ticket_id)::int AS nombre_tickets,
                       COALESCE(SUM(t.price), 0)::float AS revenus,
                       COALESCE(AVG(t.price), 0)::float AS prix_moyen
                FROM concerts c
                LEFT JOIN festivals f ON c.festival_id = f.festival_id
                LEFT JOIN tickets t ON c.concert_id = t.concert_id
                GROUP BY c.concert_id, f.festival_name
                ORDER BY revenus DESC, c.concert_id
                """
            ).fetchall()

            # Query 3: Festival summary using stored function get_festival_revenue()
            festival_rows = conn.execute(
                """
                SELECT f.festival_id, f.festival_name, f.location, f.start_date, f.end_date,
                       COUNT(DISTINCT c.concert_id)::int AS nombre_concerts,
                       COUNT(t.ticket_id)::int AS nombre_tickets,
                       get_festival_revenue(f.festival_id)::float AS revenus
                FROM festivals f
                LEFT JOIN concerts c ON f.festival_id = c.festival_id
                LEFT JOIN tickets t ON c.concert_id = t.concert_id
                GROUP BY f.festival_id
                ORDER BY revenus DESC, f.festival_id
                """
            ).fetchall()

            # Query 4: Ticket sales breakdown by ticket_type (COUNT, SUM, AVG, GROUP BY)
            ticket_type_rows = conn.execute(
                """
                SELECT ticket_type,
                       COUNT(*)::int AS nombre_tickets,
                       COALESCE(SUM(price), 0)::float AS revenus,
                       COALESCE(AVG(price), 0)::float AS prix_moyen
                FROM tickets
                GROUP BY ticket_type
                ORDER BY revenus DESC, ticket_type
                """
            ).fetchall()

            # Query 5: Above-average ticket sales by concert (Simple 1-line Subquery + JOIN)
            top_concert_rows = conn.execute(
                """
                SELECT c.concert_name,
                       COALESCE(f.festival_name, 'Festival deleted') AS festival,
                       COUNT(t.ticket_id)::int AS nombre_tickets,
                       COALESCE(SUM(t.price), 0)::float AS revenus
                FROM tickets t
                JOIN concerts c ON t.concert_id = c.concert_id
                LEFT JOIN festivals f ON c.festival_id = f.festival_id
                WHERE t.price > (SELECT AVG(price) FROM tickets)
                GROUP BY c.concert_id, c.concert_name, f.festival_name
                ORDER BY revenus DESC, c.concert_id
                """
            ).fetchall()

            # Query 6: Artist lineup & revenue summary (4-table JOIN + COUNT DISTINCT + SUM)
            artist_rows = conn.execute(
                """
                SELECT a.artist_name, a.genre, a.country,
                       COUNT(DISTINCT ca.concert_id)::int AS nombre_concerts,
                       COUNT(t.ticket_id)::int AS nombre_tickets,
                       COALESCE(SUM(t.price), 0)::float AS revenus
                FROM artists a
                LEFT JOIN concert_artists ca ON a.artist_id = ca.artist_id
                LEFT JOIN concerts c ON ca.concert_id = c.concert_id
                LEFT JOIN tickets t ON c.concert_id = t.concert_id
                GROUP BY a.artist_id, a.artist_name, a.genre, a.country
                ORDER BY nombre_concerts DESC, revenus DESC, a.artist_name
                """
            ).fetchall()

            # Query 7: Recent ticket changes logged automatically by trg_audit_ticket_changes
            audit_rows = conn.execute(
                """
                SELECT audit_id, ticket_id, concert_id, customer_name,
                       action, price::float AS price, changed_at
                FROM ticket_audit_log
                ORDER BY audit_id DESC
                LIMIT 20
                """
            ).fetchall()

        return {
            "total_tickets": totals["total_tickets"],
            "revenus_totaux": totals["revenus_totaux"],
            "prix_moyen": totals["prix_moyen"],
            "rapport_concerts": [
                {
                    "concert": {
                        "concert_id": row["concert_id"],
                        "festival_id": row["festival_id"],
                        "concert_name": row["concert_name"],
                        "concert_date": row["concert_date"],
                        "venue": row["venue"],
                        "festival_name": row["festival"],
                        "artists": [],
                    },
                    "festival": row["festival"],
                    "nombre_tickets": row["nombre_tickets"],
                    "revenus": row["revenus"],
                    "prix_moyen": row["prix_moyen"],
                }
                for row in concert_rows
            ],
            "rapport_festivals": [
                {
                    "festival": {
                        "festival_id": row["festival_id"],
                        "festival_name": row["festival_name"],
                        "location": row["location"],
                        "start_date": row["start_date"],
                        "end_date": row["end_date"],
                    },
                    "nombre_concerts": row["nombre_concerts"],
                    "nombre_tickets": row["nombre_tickets"],
                    "revenus": row["revenus"],
                }
                for row in festival_rows
            ],
            "rapport_types_tickets": ticket_type_rows,
            "concerts_au_dessus_moyenne": top_concert_rows,
            "rapport_artistes": artist_rows,
            "audit_logs": audit_rows,
        }

    concerts = get_concerts()
    festivals = get_festivals()
    artists = get_artists()
    tickets = get_tickets()
    total_rev = sum(t["price"] for t in tickets)
    avg_price = (total_rev / len(tickets)) if tickets else 0.0

    concert_summary = []
    for concert in concerts:
        c_tickets = [t for t in tickets if t["concert_id"] == concert["concert_id"]]
        c_rev = sum(t["price"] for t in c_tickets)
        concert_summary.append({
            "concert": concert,
            "festival": concert["festival_name"],
            "nombre_tickets": len(c_tickets),
            "revenus": c_rev,
            "prix_moyen": (c_rev / len(c_tickets)) if c_tickets else 0.0,
        })
    concert_summary.sort(key=lambda item: (-item["revenus"], item["concert"]["concert_id"]))

    top_concerts = []
    for concert in concerts:
        above_avg = [
            t for t in tickets
            if t["concert_id"] == concert["concert_id"] and t["price"] > avg_price
        ]
        if above_avg:
            top_concerts.append({
                "concert_name": concert["concert_name"],
                "festival": concert["festival_name"],
                "nombre_tickets": len(above_avg),
                "revenus": sum(t["price"] for t in above_avg),
            })
    top_concerts.sort(key=lambda item: (-item["revenus"], item["concert_name"]))

    type_groups = {}
    for ticket in tickets:
        tt = ticket["ticket_type"]
        type_groups.setdefault(tt, []).append(ticket["price"])
    ticket_types = sorted(
        [
            {
                "ticket_type": tt,
                "nombre_tickets": len(prices),
                "revenus": sum(prices),
                "prix_moyen": sum(prices) / len(prices),
            }
            for tt, prices in type_groups.items()
        ],
        key=lambda item: (-item["revenus"], item["ticket_type"]),
    )

    artist_summary = []
    for artist in artists:
        a_concert_ids = {
            link["concert_id"]
            for link in CONCERT_ARTISTS
            if link["artist_id"] == artist["artist_id"]
        }
        a_tickets = [t for t in tickets if t["concert_id"] in a_concert_ids]
        artist_summary.append({
            "artist_name": artist["artist_name"],
            "genre": artist["genre"],
            "country": artist["country"],
            "nombre_concerts": len(a_concert_ids),
            "nombre_tickets": len(a_tickets),
            "revenus": sum(t["price"] for t in a_tickets),
        })
    artist_summary.sort(key=lambda item: (-item["nombre_concerts"], -item["revenus"], item["artist_name"]))

    festival_summary = [
        {
            "festival": festival,
            "nombre_concerts": len([c for c in concerts if c["festival_id"] == festival["festival_id"]]),
            "nombre_tickets": len([
                t for t in tickets
                if t["concert_id"] in {c["concert_id"] for c in concerts if c["festival_id"] == festival["festival_id"]}
            ]),
            "revenus": sum(
                t["price"] for t in tickets
                if t["concert_id"] in {c["concert_id"] for c in concerts if c["festival_id"] == festival["festival_id"]}
            ),
        }
        for festival in festivals
    ]
    festival_summary.sort(key=lambda item: (-item["revenus"], item["festival"]["festival_id"]))

    return {
        "total_tickets": len(tickets),
        "revenus_totaux": total_rev,
        "prix_moyen": avg_price,
        "rapport_concerts": concert_summary,
        "rapport_festivals": festival_summary,
        "rapport_types_tickets": ticket_types,
        "concerts_au_dessus_moyenne": top_concerts,
        "rapport_artistes": artist_summary,
        "audit_logs": deepcopy(list(reversed(TICKET_AUDIT_LOG[-20:]))),
    }


def get_audit_logs():
    if DATABASE_URL:
        with _get_connection() as conn:
            return conn.execute(
                """
                SELECT audit_id, ticket_id, concert_id, customer_name,
                       action, price::float AS price, changed_at
                FROM ticket_audit_log
                ORDER BY audit_id DESC
                LIMIT 50
                """
            ).fetchall()
    return deepcopy(list(reversed(TICKET_AUDIT_LOG[-50:])))

