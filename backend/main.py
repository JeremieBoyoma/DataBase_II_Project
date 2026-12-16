"""Beginner-friendly FastAPI backend for Stage & Sounds (musicfestivaldb)."""

from datetime import date
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

try:
    from backend import database as db
    from backend import schemas
except ImportError:
    import database as db
    import schemas


app = FastAPI(
    title="Stage & Sounds API",
    description="Beginner-friendly FastAPI backend matching the musicfestivaldb PostgreSQL schema.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
def unhandled_exception_handler(_request: Request, exc: Exception):
    """Return readable JSON error details (e.g. if DATABASE_URL fails to connect)."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": f"Database/server error: {exc}"},
    )

MODULES_BY_ROLE = {
    "Admin": ["festivals", "concerts", "artistes", "tickets", "rapports", "utilisateurs"],
    "Event Manager": ["festivals", "concerts", "artistes", "rapports"],
    "Ticket Officer": ["concerts", "tickets"],
    "Customer": ["festivals", "concerts", "mes_tickets"],
}


# ------------------------------------------------------------------
# 1. HEALTH CHECK
# ------------------------------------------------------------------

@app.get("/", tags=["General"])
def read_root():
    """Check if the API is running and which database mode is active."""
    mode = "Supabase" if db.is_supabase_connected() else "Demo in-memory data"
    return {
        "app": "Stage & Sounds API",
        "status": "running",
        "database_mode": mode,
        "docs_url": "/docs",
    }


# ------------------------------------------------------------------
# 2. AUTHENTICATION
# ------------------------------------------------------------------

@app.post("/auth/login", tags=["Auth"])
def login(credentials: schemas.LoginRequest):
    """Verify username and password and return the user info + allowed modules."""
    user = db.authenticate_user(credentials.username.strip(), credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password.",
        )
    return {
        "message": "Login successful. Welcome!",
        "user": user,
        "allowed_modules": MODULES_BY_ROLE.get(user["role_name"], []),
    }


# ------------------------------------------------------------------
# 3. ROLES & USERS
# ------------------------------------------------------------------

@app.get("/roles", tags=["Roles"])
def list_roles():
    """Get all available user roles."""
    return db.get_roles()


@app.get("/users", tags=["Users"])
def list_users():
    """Get all users (passwords are never returned)."""
    return db.get_users()


@app.get("/users/{user_id}", tags=["Users"])
def get_user(user_id: int):
    """Get one user by ID."""
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    return user


@app.post("/users", status_code=status.HTTP_201_CREATED, tags=["Users"])
def create_user(payload: schemas.UserCreate):
    """Create a new user account."""
    username = payload.username.strip()
    if not db.get_role_by_id(payload.role_id):
        raise HTTPException(status_code=400, detail="Selected role does not exist.")
    if db.get_user_by_username(username):
        raise HTTPException(status_code=409, detail="That username is already taken.")

    return db.add_user(
        username=username,
        password=payload.password,
        full_name=payload.full_name.strip(),
        email=payload.email.strip(),
        role_id=payload.role_id,
    )


@app.put("/users/{user_id}", tags=["Users"])
def update_user(user_id: int, payload: schemas.UserUpdate):
    """Update an existing user account."""
    if not db.get_user_by_id(user_id):
        raise HTTPException(status_code=404, detail="User not found.")
    if not db.get_role_by_id(payload.role_id):
        raise HTTPException(status_code=400, detail="Selected role does not exist.")

    username = payload.username.strip()
    existing = db.get_user_by_username(username)
    if existing and existing["user_id"] != user_id:
        raise HTTPException(status_code=409, detail="That username is already taken.")

    return db.update_user(
        user_id=user_id,
        username=username,
        password=payload.password or "",
        full_name=payload.full_name.strip(),
        email=payload.email.strip(),
        role_id=payload.role_id,
    )


@app.delete("/users/{user_id}", tags=["Users"])
def delete_user(user_id: int):
    """Delete a user."""
    if not db.delete_user(user_id):
        raise HTTPException(status_code=404, detail="User not found.")
    return {"message": "User deleted."}


# ------------------------------------------------------------------
# 4. FESTIVALS
# ------------------------------------------------------------------

@app.get("/festivals", tags=["Festivals"])
def list_festivals():
    """Get all festivals."""
    return db.get_festivals()


@app.get("/festivals/{festival_id}", tags=["Festivals"])
def get_festival(festival_id: int):
    """Get one festival by ID."""
    festival = db.get_festival_by_id(festival_id)
    if not festival:
        raise HTTPException(status_code=404, detail="Festival not found.")
    return festival


@app.post("/festivals", status_code=status.HTTP_201_CREATED, tags=["Festivals"])
def create_festival(payload: schemas.FestivalInput):
    """Add a new festival."""
    return db.add_festival(
        festival_name=payload.festival_name.strip(),
        location=payload.location.strip(),
        start_date=payload.start_date.isoformat(),
        end_date=payload.end_date.isoformat(),
    )


@app.put("/festivals/{festival_id}", tags=["Festivals"])
def update_festival(festival_id: int, payload: schemas.FestivalInput):
    """Update a festival while ensuring its concerts still fit inside its dates."""
    if not db.get_festival_by_id(festival_id):
        raise HTTPException(status_code=404, detail="Festival not found.")

    start_str = payload.start_date.isoformat()
    end_str = payload.end_date.isoformat()
    for concert in db.get_concerts():
        concert_day = str(concert["concert_date"])[:10]
        if concert["festival_id"] == festival_id and not (start_str <= concert_day <= end_str):
            raise HTTPException(
                status_code=400,
                detail="The festival dates must include all of its concerts.",
            )

    return db.update_festival(
        festival_id=festival_id,
        festival_name=payload.festival_name.strip(),
        location=payload.location.strip(),
        start_date=start_str,
        end_date=end_str,
    )


@app.delete("/festivals/{festival_id}", tags=["Festivals"])
def delete_festival(festival_id: int):
    """Delete a festival and its associated concerts and tickets."""
    if not db.delete_festival(festival_id):
        raise HTTPException(status_code=404, detail="Festival not found.")
    return {"message": "Festival deleted."}


# ------------------------------------------------------------------
# 5. ARTISTS
# ------------------------------------------------------------------

@app.get("/artists", tags=["Artists"])
def list_artists():
    """Get all artists."""
    return db.get_artists()


@app.get("/artists/{artist_id}", tags=["Artists"])
def get_artist(artist_id: int):
    """Get one artist by ID."""
    artist = db.get_artist_by_id(artist_id)
    if not artist:
        raise HTTPException(status_code=404, detail="Artist not found.")
    return artist


@app.post("/artists", status_code=status.HTTP_201_CREATED, tags=["Artists"])
def create_artist(payload: schemas.ArtistInput):
    """Add a new artist."""
    return db.add_artist(
        artist_name=payload.artist_name.strip(),
        genre=payload.genre.strip(),
        country=payload.country.strip(),
    )


@app.put("/artists/{artist_id}", tags=["Artists"])
def update_artist(artist_id: int, payload: schemas.ArtistInput):
    """Update an artist."""
    updated = db.update_artist(
        artist_id=artist_id,
        artist_name=payload.artist_name.strip(),
        genre=payload.genre.strip(),
        country=payload.country.strip(),
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Artist not found.")
    return updated


@app.delete("/artists/{artist_id}", tags=["Artists"])
def delete_artist(artist_id: int):
    """Delete an artist and remove them from concerts."""
    if not db.delete_artist(artist_id):
        raise HTTPException(status_code=404, detail="Artist not found.")
    return {"message": "Artist deleted."}


# ------------------------------------------------------------------
# 6. CONCERTS
# ------------------------------------------------------------------

def _validate_concert_links(payload: schemas.ConcertInput):
    festival = db.get_festival_by_id(payload.festival_id)
    if not festival:
        raise HTTPException(status_code=400, detail="The selected festival does not exist.")

    concert_day = payload.concert_date.date().isoformat()
    if not (str(festival["start_date"]) <= concert_day <= str(festival["end_date"])):
        raise HTTPException(
            status_code=400,
            detail="The concert date must fall within the festival dates.",
        )

    for artist_id in payload.artist_ids:
        if not db.get_artist_by_id(artist_id):
            raise HTTPException(
                status_code=400,
                detail=f"Artist with ID {artist_id} does not exist.",
            )


@app.get("/concerts", tags=["Concerts"])
def list_concerts():
    """Get all concerts with festival names and artist lists."""
    return db.get_concerts()


@app.get("/concerts/{concert_id}", tags=["Concerts"])
def get_concert(concert_id: int):
    """Get one concert by ID."""
    concert = db.get_concert_by_id(concert_id)
    if not concert:
        raise HTTPException(status_code=404, detail="Concert not found.")
    return concert


@app.post("/concerts", status_code=status.HTTP_201_CREATED, tags=["Concerts"])
def create_concert(payload: schemas.ConcertInput):
    """Add a new concert and link its artists."""
    _validate_concert_links(payload)
    return db.add_concert(
        festival_id=payload.festival_id,
        concert_name=payload.concert_name.strip(),
        concert_date=payload.concert_date.strftime("%Y-%m-%d %H:%M:%S"),
        venue=payload.venue.strip(),
        artist_ids=payload.artist_ids,
    )


@app.put("/concerts/{concert_id}", tags=["Concerts"])
def update_concert(concert_id: int, payload: schemas.ConcertInput):
    """Update a concert and its artist lineup."""
    if not db.get_concert_by_id(concert_id):
        raise HTTPException(status_code=404, detail="Concert not found.")
    _validate_concert_links(payload)
    return db.update_concert(
        concert_id=concert_id,
        festival_id=payload.festival_id,
        concert_name=payload.concert_name.strip(),
        concert_date=payload.concert_date.strftime("%Y-%m-%d %H:%M:%S"),
        venue=payload.venue.strip(),
        artist_ids=payload.artist_ids,
    )


@app.delete("/concerts/{concert_id}", tags=["Concerts"])
def delete_concert(concert_id: int):
    """Delete a concert and its associated tickets."""
    if not db.delete_concert(concert_id):
        raise HTTPException(status_code=404, detail="Concert not found.")
    return {"message": "Concert deleted."}


# ------------------------------------------------------------------
# 7. TICKETS
# ------------------------------------------------------------------

@app.get("/tickets", tags=["Tickets"])
def list_tickets(
    concert_id: Optional[int] = Query(default=None, description="Filter tickets by concert_id"),
    customer_name: Optional[str] = Query(default=None, description="Filter tickets by customer_name"),
):
    """Get all tickets, optionally filtered by concert_id or customer_name."""
    tickets = db.get_tickets()
    if concert_id is not None:
        tickets = [t for t in tickets if t["concert_id"] == concert_id]
    if customer_name is not None:
        tickets = [t for t in tickets if t["customer_name"] == customer_name]
    return tickets


@app.post("/tickets", status_code=status.HTTP_201_CREATED, tags=["Tickets"])
def create_ticket(payload: schemas.TicketCreate):
    """Record a ticket sale or purchase."""
    if not db.get_concert_by_id(payload.concert_id):
        raise HTTPException(status_code=400, detail="The selected concert was not found.")

    return db.add_ticket(
        concert_id=payload.concert_id,
        customer_name=payload.customer_name.strip(),
        ticket_type=payload.ticket_type,
        price=payload.price,
        purchase_date=date.today().isoformat(),
    )


@app.delete("/tickets/{ticket_id}", tags=["Tickets"])
def delete_ticket(ticket_id: int):
    """Delete a ticket."""
    if not db.delete_ticket(ticket_id):
        raise HTTPException(status_code=404, detail="Ticket not found.")
    return {"message": "Ticket deleted."}


# ------------------------------------------------------------------
# 8. REPORTS
# ------------------------------------------------------------------

@app.get("/reports", tags=["Reports"])
def get_reports():
    """Generate ticket sales and revenue summaries using SQL aggregations."""
    return db.get_reports()


@app.get("/audit-logs", tags=["Reports"])
def get_audit_logs():
    """Return recent ticket sales/deletion records logged by database triggers."""
    return db.get_audit_logs()
