"""Beginner-friendly FastAPI backend for the festival project."""

from datetime import date, datetime
from typing import Literal

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

import data


app = FastAPI(
    title="Stage & Sounds API",
    description="A simple FastAPI backend using the project's demo data.",
    version="1.0.0",
)

# This allows a separate frontend to call the API during development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def clean_text(value: str) -> str:
    """Remove extra spaces and reject empty text."""
    value = value.strip()
    if not value:
        raise ValueError("Text cannot be empty")
    return value


def valid_time(value: str) -> str:
    """Require a 24-hour HH:MM time."""
    try:
        parsed = datetime.strptime(value, "%H:%M")
    except ValueError as error:
        raise ValueError("Time must use the HH:MM format") from error
    if parsed.strftime("%H:%M") != value:
        raise ValueError("Time must use the HH:MM format")
    return value


class FestivalCreate(BaseModel):
    nom: str = Field(min_length=1)
    lieu: str = Field(min_length=1)
    date_debut: date
    date_fin: date

    _clean_nom = field_validator("nom")(clean_text)
    _clean_lieu = field_validator("lieu")(clean_text)


class ArtistCreate(BaseModel):
    nom: str = Field(min_length=1)
    genre: str = Field(min_length=1)
    pays: str = Field(min_length=1)

    _clean_nom = field_validator("nom")(clean_text)
    _clean_genre = field_validator("genre")(clean_text)
    _clean_pays = field_validator("pays")(clean_text)


class ConcertCreate(BaseModel):
    festival_id: int = Field(gt=0)
    titre: str = Field(min_length=1)
    date: date
    heure: str
    salle: str = Field(min_length=1)
    artist_ids: list[int] = Field(default_factory=list)

    _clean_titre = field_validator("titre")(clean_text)
    _clean_salle = field_validator("salle")(clean_text)
    _valid_time = field_validator("heure")(valid_time)


class TicketCreate(BaseModel):
    concert_id: int = Field(gt=0)
    user_id: int = Field(gt=0)
    type_ticket: Literal["Standard", "VIP", "Student"]
    prix: float = Field(gt=0)


class UserCreate(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)
    nom_complet: str = Field(min_length=1)
    email: str = Field(min_length=1)
    role_id: int = Field(gt=0)

    _clean_username = field_validator("username")(clean_text)
    _clean_nom_complet = field_validator("nom_complet")(clean_text)
    _clean_email = field_validator("email")(clean_text)


class UserUpdate(BaseModel):
    username: str = Field(min_length=1)
    password: str | None = None
    nom_complet: str = Field(min_length=1)
    email: str = Field(min_length=1)
    role_id: int = Field(gt=0)

    _clean_username = field_validator("username")(clean_text)
    _clean_nom_complet = field_validator("nom_complet")(clean_text)
    _clean_email = field_validator("email")(clean_text)


class LoginRequest(BaseModel):
    username: str
    password: str


def require_festival(festival_id: int):
    festival = data.get_festival_by_id(festival_id)
    if festival is None:
        raise HTTPException(status_code=404, detail="Festival not found")
    return festival


def require_artist(artist_id: int):
    artist = data.get_artist_by_id(artist_id)
    if artist is None:
        raise HTTPException(status_code=404, detail=f"Artist {artist_id} not found")
    return artist


def require_concert(concert_id: int):
    concert = data.get_concert_by_id(concert_id)
    if concert is None:
        raise HTTPException(status_code=404, detail="Concert not found")
    return concert


def require_user(user_id: int):
    user = data.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def validate_festival_dates(date_debut: date, date_fin: date) -> None:
    if date_fin < date_debut:
        raise HTTPException(
            status_code=400,
            detail="The end date cannot be before the start date",
        )


def validate_concert(concert: ConcertCreate) -> None:
    festival = require_festival(concert.festival_id)
    concert_date = concert.date.isoformat()
    if not festival["date_debut"] <= concert_date <= festival["date_fin"]:
        raise HTTPException(
            status_code=400,
            detail="The concert date must be inside the festival dates",
        )
    for artist_id in concert.artist_ids:
        require_artist(artist_id)


@app.get("/")
def home():
    return {
        "message": "Stage & Sounds API is running",
        "documentation": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/roles")
def get_roles():
    return data.get_roles()


@app.post("/api/login")
def login(request: LoginRequest):
    user = data.authenticate_user(request.username, request.password)
    if user is None:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return user


@app.get("/api/festivals")
def get_festivals():
    return data.get_festivals()


@app.get("/api/festivals/{festival_id}")
def get_festival(festival_id: int):
    return require_festival(festival_id)


@app.post("/api/festivals", status_code=status.HTTP_201_CREATED)
def create_festival(request: FestivalCreate):
    validate_festival_dates(request.date_debut, request.date_fin)
    return data.add_festival(
        request.nom,
        request.lieu,
        request.date_debut.isoformat(),
        request.date_fin.isoformat(),
    )


@app.put("/api/festivals/{festival_id}")
def update_festival(festival_id: int, request: FestivalCreate):
    require_festival(festival_id)
    validate_festival_dates(request.date_debut, request.date_fin)

    start = request.date_debut.isoformat()
    end = request.date_fin.isoformat()
    for concert in data.get_concerts():
        if concert["festival_id"] == festival_id and not start <= concert["date"] <= end:
            raise HTTPException(
                status_code=400,
                detail="The new dates must include every concert in this festival",
            )

    return data.update_festival(
        festival_id,
        request.nom,
        request.lieu,
        start,
        end,
    )


@app.delete("/api/festivals/{festival_id}")
def delete_festival(festival_id: int):
    if not data.delete_festival(festival_id):
        raise HTTPException(status_code=404, detail="Festival not found")
    return {"message": "Festival deleted"}


@app.get("/api/artists")
def get_artists():
    return data.get_artists()


@app.get("/api/artists/{artist_id}")
def get_artist(artist_id: int):
    return require_artist(artist_id)


@app.post("/api/artists", status_code=status.HTTP_201_CREATED)
def create_artist(request: ArtistCreate):
    return data.add_artist(request.nom, request.genre, request.pays)


@app.put("/api/artists/{artist_id}")
def update_artist(artist_id: int, request: ArtistCreate):
    require_artist(artist_id)
    return data.update_artist(artist_id, request.nom, request.genre, request.pays)


@app.delete("/api/artists/{artist_id}")
def delete_artist(artist_id: int):
    if not data.delete_artist(artist_id):
        raise HTTPException(status_code=404, detail="Artist not found")
    return {"message": "Artist deleted"}


@app.get("/api/concerts")
def get_concerts():
    return data.get_concerts()


@app.get("/api/concerts/{concert_id}")
def get_concert(concert_id: int):
    return require_concert(concert_id)


@app.post("/api/concerts", status_code=status.HTTP_201_CREATED)
def create_concert(request: ConcertCreate):
    validate_concert(request)
    return data.add_concert(
        request.festival_id,
        request.titre,
        request.date.isoformat(),
        request.heure,
        request.salle,
        request.artist_ids,
    )


@app.put("/api/concerts/{concert_id}")
def update_concert(concert_id: int, request: ConcertCreate):
    require_concert(concert_id)
    validate_concert(request)
    return data.update_concert(
        concert_id,
        request.festival_id,
        request.titre,
        request.date.isoformat(),
        request.heure,
        request.salle,
        request.artist_ids,
    )


@app.delete("/api/concerts/{concert_id}")
def delete_concert(concert_id: int):
    if not data.delete_concert(concert_id):
        raise HTTPException(status_code=404, detail="Concert not found")
    return {"message": "Concert deleted"}


@app.get("/api/tickets")
def get_tickets(concert_id: int | None = None):
    tickets = data.get_tickets()
    if concert_id is not None:
        tickets = [ticket for ticket in tickets if ticket["concert_id"] == concert_id]
    return tickets


@app.get("/api/tickets/{ticket_id}")
def get_ticket(ticket_id: int):
    ticket = data.get_ticket_by_id(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@app.post("/api/tickets", status_code=status.HTTP_201_CREATED)
def create_ticket(request: TicketCreate):
    require_concert(request.concert_id)
    require_user(request.user_id)
    return data.add_ticket(
        request.concert_id,
        request.user_id,
        request.type_ticket,
        request.prix,
        date.today().isoformat(),
    )


@app.delete("/api/tickets/{ticket_id}")
def delete_ticket(ticket_id: int):
    if not data.delete_ticket(ticket_id):
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {"message": "Ticket deleted"}


@app.get("/api/users")
def get_users():
    return data.get_users()


@app.get("/api/users/{user_id}")
def get_user(user_id: int):
    return require_user(user_id)


@app.post("/api/users", status_code=status.HTTP_201_CREATED)
def create_user(request: UserCreate):
    if data.get_role_by_id(request.role_id) is None:
        raise HTTPException(status_code=400, detail="Role not found")
    if data.get_user_by_username(request.username):
        raise HTTPException(status_code=409, detail="Username already exists")
    return data.add_user(
        request.username,
        request.password,
        request.nom_complet,
        request.email,
        request.role_id,
    )


@app.put("/api/users/{user_id}")
def update_user(user_id: int, request: UserUpdate):
    require_user(user_id)
    if data.get_role_by_id(request.role_id) is None:
        raise HTTPException(status_code=400, detail="Role not found")
    existing = data.get_user_by_username(request.username)
    if existing and existing["id"] != user_id:
        raise HTTPException(status_code=409, detail="Username already exists")
    return data.update_user(
        user_id,
        request.username,
        request.password or "",
        request.nom_complet,
        request.email,
        request.role_id,
    )


@app.delete("/api/users/{user_id}")
def delete_user(user_id: int):
    if not data.delete_user(user_id):
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted"}


@app.get("/api/reports")
def get_reports():
    concerts = data.get_concerts()
    festivals = data.get_festivals()
    tickets = data.get_tickets()

    concert_reports = []
    for concert in concerts:
        concert_tickets = [
            ticket for ticket in tickets if ticket["concert_id"] == concert["id"]
        ]
        concert_reports.append({
            "concert": concert,
            "nombre_tickets": len(concert_tickets),
            "revenus": sum(ticket["prix"] for ticket in concert_tickets),
        })

    festival_reports = []
    for festival in festivals:
        concert_ids = {
            concert["id"]
            for concert in concerts
            if concert["festival_id"] == festival["id"]
        }
        festival_tickets = [
            ticket for ticket in tickets if ticket["concert_id"] in concert_ids
        ]
        festival_reports.append({
            "festival": festival,
            "nombre_concerts": len(concert_ids),
            "nombre_tickets": len(festival_tickets),
            "revenus": sum(ticket["prix"] for ticket in festival_tickets),
        })

    return {
        "concerts": concert_reports,
        "festivals": festival_reports,
        "total_tickets": len(tickets),
        "revenus_totaux": sum(ticket["prix"] for ticket in tickets),
    }
