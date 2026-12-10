"""Mock data and access functions, to be replaced with SQL queries later."""

from copy import deepcopy


ROLES = [
    {"id": 1, "nom": "Admin", "description": "Full access, including user management."},
    {"id": 2, "nom": "Event Manager", "description": "Manage events and reports."},
    {"id": 3, "nom": "Ticket Officer", "description": "Manage ticketing and view concerts."},
    {"id": 4, "nom": "Customer", "description": "Browse festivals and concerts, and manage personal tickets."},
]

USERS = [
    {"id": 1, "username": "admin", "password": "admin123", "nom_complet": "Administrator",
     "email": "admin@festival.local", "role_id": 1},
    {"id": 2, "username": "manager", "password": "manager123", "nom_complet": "Event Team",
     "email": "manager@festival.local", "role_id": 2},
    {"id": 3, "username": "officer", "password": "officer123", "nom_complet": "Ticketing Agent",
     "email": "officer@festival.local", "role_id": 3},
    {"id": 4, "username": "client", "password": "client123", "nom_complet": "Camille Client",
     "email": "client@festival.local", "role_id": 4},
]

FESTIVALS = [
    {"id": 1, "nom": "Sonic Sun", "lieu": "Lyon, France",
     "date_debut": "2027-06-18", "date_fin": "2027-06-20"},
    {"id": 2, "nom": "Electric Nights", "lieu": "Marseille, France",
     "date_debut": "2027-07-09", "date_fin": "2027-07-10"},
]

ARTISTS = [
    {"id": 1, "nom": "The Dawns", "genre": "Pop", "pays": "France"},
    {"id": 2, "nom": "Mina Sol", "genre": "Electronic", "pays": "Belgium"},
    {"id": 3, "nom": "The Paper Moons", "genre": "Rock", "pays": "United Kingdom"},
]

CONCERTS = [
    {"id": 1, "festival_id": 1, "titre": "Opening in Light", "date": "2027-06-18",
     "heure": "19:30", "salle": "Main Stage"},
    {"id": 2, "festival_id": 1, "titre": "Guitar Night", "date": "2027-06-19",
     "heure": "21:00", "salle": "Park Stage"},
    {"id": 3, "festival_id": 2, "titre": "Night Waves", "date": "2027-07-09",
     "heure": "20:00", "salle": "Harbor Esplanade"},
]

CONCERT_ARTISTS = [
    {"concert_id": 1, "artist_id": 1},
    {"concert_id": 1, "artist_id": 2},
    {"concert_id": 2, "artist_id": 3},
    {"concert_id": 3, "artist_id": 2},
]

TICKETS = [
    {"id": 1, "concert_id": 1, "user_id": 4, "type_ticket": "Standard",
     "prix": 45.0, "date_achat": "2026-12-01"},
    {"id": 2, "concert_id": 2, "user_id": 4, "type_ticket": "Student",
     "prix": 28.0, "date_achat": "2026-12-02"},
]


def _copie(lignes):
    """Prevent routes from modifying the global lists directly."""
    return deepcopy(lignes)


def _prochain_id(lignes):
    return max((ligne["id"] for ligne in lignes), default=0) + 1


def _trouver(lignes, identifiant):
    return next((ligne for ligne in lignes if ligne["id"] == identifiant), None)


def get_roles():
    return _copie(ROLES)


def get_role_by_id(role_id):
    return _copie([role for role in ROLES if role["id"] == role_id])[0] if _trouver(ROLES, role_id) else None


def get_users():
    utilisateurs = []
    for utilisateur in USERS:
        resultat = {cle: valeur for cle, valeur in utilisateur.items() if cle != "password"}
        role = _trouver(ROLES, utilisateur["role_id"])
        resultat["role"] = role["nom"] if role else "Unknown"
        utilisateurs.append(resultat)
    return _copie(utilisateurs)


def get_user_by_id(user_id):
    utilisateur = _trouver(USERS, user_id)
    if utilisateur is None:
        return None
    resultat = {cle: valeur for cle, valeur in utilisateur.items() if cle != "password"}
    role = _trouver(ROLES, resultat["role_id"])
    resultat["role"] = role["nom"] if role else "Unknown"
    return _copie(resultat)


def get_user_by_username(username):
    utilisateur = next((user for user in USERS if user["username"] == username), None)
    if utilisateur is None:
        return None
    resultat = {cle: valeur for cle, valeur in utilisateur.items() if cle != "password"}
    role = _trouver(ROLES, resultat["role_id"])
    resultat["role"] = role["nom"] if role else "Unknown"
    return _copie(resultat)


def authenticate_user(username, password):
    utilisateur = next(
        (user for user in USERS if user["username"] == username and user["password"] == password),
        None,
    )
    return get_user_by_id(utilisateur["id"]) if utilisateur else None


def add_user(username, password, nom_complet, email, role_id):
    utilisateur = {
        "id": _prochain_id(USERS), "username": username, "password": password,
        "nom_complet": nom_complet, "email": email, "role_id": role_id,
    }
    USERS.append(utilisateur)
    return get_user_by_id(utilisateur["id"])


def update_user(user_id, username, password, nom_complet, email, role_id):
    utilisateur = _trouver(USERS, user_id)
    if utilisateur is None:
        return None
    utilisateur.update({
        "username": username, "nom_complet": nom_complet,
        "email": email, "role_id": role_id,
    })
    if password:
        utilisateur["password"] = password
    return get_user_by_id(user_id)


def delete_user(user_id):
    global USERS, TICKETS
    avant = len(USERS)
    USERS = [user for user in USERS if user["id"] != user_id]
    TICKETS = [ticket for ticket in TICKETS if ticket["user_id"] != user_id]
    return len(USERS) < avant


def get_festivals():
    return _copie(FESTIVALS)


def get_festival_by_id(festival_id):
    festival = _trouver(FESTIVALS, festival_id)
    return _copie(festival) if festival else None


def add_festival(nom, lieu, date_debut, date_fin):
    festival = {
        "id": _prochain_id(FESTIVALS), "nom": nom, "lieu": lieu,
        "date_debut": date_debut, "date_fin": date_fin,
    }
    FESTIVALS.append(festival)
    return _copie(festival)


def update_festival(festival_id, nom, lieu, date_debut, date_fin):
    festival = _trouver(FESTIVALS, festival_id)
    if festival is None:
        return None
    festival.update({
        "nom": nom, "lieu": lieu, "date_debut": date_debut, "date_fin": date_fin,
    })
    return _copie(festival)


def delete_festival(festival_id):
    global FESTIVALS, CONCERTS, CONCERT_ARTISTS, TICKETS
    if _trouver(FESTIVALS, festival_id) is None:
        return False
    ids_concerts = {concert["id"] for concert in CONCERTS if concert["festival_id"] == festival_id}
    FESTIVALS = [festival for festival in FESTIVALS if festival["id"] != festival_id]
    CONCERTS = [concert for concert in CONCERTS if concert["id"] not in ids_concerts]
    CONCERT_ARTISTS = [lien for lien in CONCERT_ARTISTS if lien["concert_id"] not in ids_concerts]
    TICKETS = [ticket for ticket in TICKETS if ticket["concert_id"] not in ids_concerts]
    return True


def get_artists():
    return _copie(ARTISTS)


def get_artist_by_id(artist_id):
    artiste = _trouver(ARTISTS, artist_id)
    return _copie(artiste) if artiste else None


def add_artist(nom, genre, pays):
    artiste = {"id": _prochain_id(ARTISTS), "nom": nom, "genre": genre, "pays": pays}
    ARTISTS.append(artiste)
    return _copie(artiste)


def update_artist(artist_id, nom, genre, pays):
    artiste = _trouver(ARTISTS, artist_id)
    if artiste is None:
        return None
    artiste.update({"nom": nom, "genre": genre, "pays": pays})
    return _copie(artiste)


def delete_artist(artist_id):
    global ARTISTS, CONCERT_ARTISTS
    if _trouver(ARTISTS, artist_id) is None:
        return False
    ARTISTS = [artiste for artiste in ARTISTS if artiste["id"] != artist_id]
    CONCERT_ARTISTS = [lien for lien in CONCERT_ARTISTS if lien["artist_id"] != artist_id]
    return True


def get_concerts():
    concerts = []
    for concert in CONCERTS:
        resultat = dict(concert)
        festival = _trouver(FESTIVALS, concert["festival_id"])
        resultat["festival_nom"] = festival["nom"] if festival else "Festival deleted"
        ids_artistes = [
            lien["artist_id"] for lien in CONCERT_ARTISTS
            if lien["concert_id"] == concert["id"]
        ]
        resultat["artistes"] = [
            artiste["nom"] for artiste in ARTISTS if artiste["id"] in ids_artistes
        ]
        concerts.append(resultat)
    return _copie(concerts)


def get_concert_by_id(concert_id):
    return next((concert for concert in get_concerts() if concert["id"] == concert_id), None)


def _enregistrer_artistes(concert_id, artist_ids):
    global CONCERT_ARTISTS
    ids_valides = {artiste["id"] for artiste in ARTISTS}
    CONCERT_ARTISTS = [
        lien for lien in CONCERT_ARTISTS if lien["concert_id"] != concert_id
    ]
    for artist_id in set(map(int, artist_ids)):
        if artist_id in ids_valides:
            CONCERT_ARTISTS.append({"concert_id": concert_id, "artist_id": artist_id})


def add_concert(festival_id, titre, concert_date, heure, salle, artist_ids):
    concert = {
        "id": _prochain_id(CONCERTS), "festival_id": festival_id,
        "titre": titre, "date": concert_date, "heure": heure, "salle": salle,
    }
    CONCERTS.append(concert)
    _enregistrer_artistes(concert["id"], artist_ids)
    return get_concert_by_id(concert["id"])


def update_concert(concert_id, festival_id, titre, concert_date, heure, salle, artist_ids):
    concert = _trouver(CONCERTS, concert_id)
    if concert is None:
        return None
    concert.update({
        "festival_id": festival_id, "titre": titre, "date": concert_date,
        "heure": heure, "salle": salle,
    })
    _enregistrer_artistes(concert_id, artist_ids)
    return get_concert_by_id(concert_id)


def delete_concert(concert_id):
    global CONCERTS, CONCERT_ARTISTS, TICKETS
    if _trouver(CONCERTS, concert_id) is None:
        return False
    CONCERTS = [concert for concert in CONCERTS if concert["id"] != concert_id]
    CONCERT_ARTISTS = [lien for lien in CONCERT_ARTISTS if lien["concert_id"] != concert_id]
    TICKETS = [ticket for ticket in TICKETS if ticket["concert_id"] != concert_id]
    return True


def get_tickets():
    resultats = []
    for ticket in TICKETS:
        resultat = dict(ticket)
        concert = _trouver(CONCERTS, ticket["concert_id"])
        utilisateur = _trouver(USERS, ticket["user_id"])
        resultat["concert_titre"] = concert["titre"] if concert else "Concert deleted"
        resultat["client_nom"] = utilisateur["nom_complet"] if utilisateur else "User deleted"
        festival = _trouver(FESTIVALS, concert["festival_id"]) if concert else None
        resultat["festival_nom"] = festival["nom"] if festival else "Festival deleted"
        resultats.append(resultat)
    return _copie(resultats)


def get_ticket_by_id(ticket_id):
    return next((ticket for ticket in get_tickets() if ticket["id"] == ticket_id), None)


def add_ticket(concert_id, user_id, type_ticket, prix, date_achat):
    ticket = {
        "id": _prochain_id(TICKETS), "concert_id": concert_id, "user_id": user_id,
        "type_ticket": type_ticket, "prix": prix, "date_achat": date_achat,
    }
    TICKETS.append(ticket)
    return get_ticket_by_id(ticket["id"])


def delete_ticket(ticket_id):
    global TICKETS
    avant = len(TICKETS)
    TICKETS = [ticket for ticket in TICKETS if ticket["id"] != ticket_id]
    return len(TICKETS) < avant
