"""Flask application for managing a music festival."""

from datetime import date, datetime
from functools import wraps
from math import isfinite

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

import data


app = Flask(__name__)
app.secret_key = "cle-de-developpement-a-remplacer"

# These lists control both navigation visibility and route access.
MODULES_PAR_ROLE = {
    "Admin": ["festivals", "concerts", "artistes", "tickets", "rapports", "utilisateurs"],
    "Event Manager": ["festivals", "concerts", "artistes", "rapports"],
    "Ticket Officer": ["concerts", "tickets"],
    "Customer": ["festivals", "concerts", "mes_tickets"],
}


@app.before_request
def charger_utilisateur():
    """Load the session user for routes and templates."""
    user_id = session.get("user_id")
    g.user = data.get_user_by_id(user_id) if user_id is not None else None
    if user_id is not None and g.user is None:
        session.clear()


@app.context_processor
def partager_donnees_de_navigation():
    """Make the current user and available modules accessible to every page."""
    role = g.user["role"] if g.user else None
    return {
        "utilisateur_connecte": g.user,
        "modules_autorises": MODULES_PAR_ROLE.get(role, []),
    }


def login_required(view):
    """Redirect to login when a protected page has no active user session."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.user is None:
            flash("Log in to access this page.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapper


def role_required(*roles):
    """Allow a route only to the specified roles."""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if g.user is None:
                flash("Log in to access this page.", "warning")
                return redirect(url_for("login"))
            if g.user["role"] not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapper

    return decorator


def formulaire_valide(champs):
    """Check that the requested form fields contain values."""
    return all(request.form.get(champ, "").strip() for champ in champs)


def date_valide(valeur):
    """Check that a date follows the ISO YYYY-MM-DD format."""
    try:
        return date.fromisoformat(valeur)
    except (TypeError, ValueError):
        return None


def heure_valide(valeur):
    """Check that a time uses the 24-hour HH:MM format."""
    try:
        datetime.strptime(valeur, "%H:%M")
        return True
    except (TypeError, ValueError):
        return False


def artistes_valides(identifiants):
    """Check that every selected artist exists."""
    for identifiant in identifiants:
        artist_id = int_or_none(identifiant)
        if artist_id is None or data.get_artist_by_id(artist_id) is None:
            return False
    return True


def concerts_dans_periode(festival_id, date_debut, date_fin):
    """Prevent festival date changes from making its concerts invalid."""
    return all(
        date_debut <= concert["date"] <= date_fin
        for concert in data.get_concerts()
        if concert["festival_id"] == festival_id
    )


def identifiant_formulaire(nom):
    """Convert a form identifier to an integer, or return None."""
    try:
        return int(request.form.get(nom, ""))
    except (TypeError, ValueError):
        return None


def rendu_formulaire_artiste(artiste=None):
    return render_template("artists.html", artistes=data.get_artists(), artiste=artiste)


@app.route("/", methods=["GET", "POST"])
def login():
    """Display the login form and create a valid session."""
    if g.user:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        utilisateur = data.authenticate_user(username, password)
        if utilisateur:
            session.clear()
            session["user_id"] = utilisateur["id"]
            flash("Login successful. Welcome!", "success")
            return redirect(url_for("dashboard"))
        flash("Incorrect username or password.", "danger")
    return render_template("login.html")


@app.route("/deconnexion", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    festivals = data.get_festivals()
    concerts = data.get_concerts()
    tickets = data.get_tickets()
    if g.user["role"] == "Customer":
        tickets = [ticket for ticket in tickets if ticket["user_id"] == g.user["id"]]

    cartes = {
        "festivals": {
            "titre": "Festivals",
            "description": "Browse festivals and their dates.",
            "url": "festivals",
            "compteur": len(festivals),
        },
        "concerts": {
            "titre": "Concerts",
            "description": "View the music lineup.",
            "url": "concerts",
            "compteur": len(concerts),
        },
        "artistes": {
            "titre": "Artists",
            "description": "Manage artists and their information.",
            "url": "artists",
            "compteur": len(data.get_artists()),
        },
        "tickets": {
            "titre": "Ticketing",
            "description": "Sell and view tickets.",
            "url": "tickets",
            "compteur": len(tickets),
        },
        "mes_tickets": {
            "titre": "My tickets",
            "description": "Buy tickets and view your bookings.",
            "url": "tickets",
            "compteur": len(tickets),
        },
        "rapports": {
            "titre": "Reports",
            "description": "Track ticket sales and revenue.",
            "url": "reports",
            "compteur": len(concerts),
        },
        "utilisateurs": {
            "titre": "Users",
            "description": "Manage user accounts and roles.",
            "url": "users",
            "compteur": len(data.get_users()),
        },
    }
    return render_template(
        "dashboard.html",
        cartes=[cartes[module] for module in MODULES_PAR_ROLE[g.user["role"]]],
        nombre_festivals=len(festivals),
        nombre_concerts=len(concerts),
        nombre_tickets=len(tickets),
    )


@app.route("/festivals", methods=["GET", "POST"])
@login_required
@role_required("Admin", "Event Manager", "Customer")
def festivals():
    peut_modifier = g.user["role"] in ("Admin", "Event Manager")
    if request.method == "POST":
        if not peut_modifier:
            abort(403)
        nom = request.form.get("nom", "").strip()
        lieu = request.form.get("lieu", "").strip()
        debut = request.form.get("date_debut", "").strip()
        fin = request.form.get("date_fin", "").strip()
        date_debut = date_valide(debut)
        date_fin = date_valide(fin)
        if not formulaire_valide(["nom", "lieu", "date_debut", "date_fin"]):
            flash("All fields are required.", "danger")
        elif not date_debut or not date_fin or date_fin < date_debut:
            flash("The dates are invalid or the end date is before the start date.", "danger")
        else:
            data.add_festival(nom, lieu, debut, fin)
            flash("Festival added.", "success")
            return redirect(url_for("festivals"))
    return render_template(
        "festivals.html",
        festivals=data.get_festivals(),
        festival=None,
        peut_modifier=peut_modifier,
    )


@app.route("/festivals/<int:festival_id>/modifier", methods=["GET", "POST"])
@login_required
@role_required("Admin", "Event Manager")
def modifier_festival(festival_id):
    festival = data.get_festival_by_id(festival_id)
    if festival is None:
        abort(404)
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        lieu = request.form.get("lieu", "").strip()
        debut = request.form.get("date_debut", "").strip()
        fin = request.form.get("date_fin", "").strip()
        date_debut = date_valide(debut)
        date_fin = date_valide(fin)
        if not formulaire_valide(["nom", "lieu", "date_debut", "date_fin"]):
            flash("All fields are required.", "danger")
        elif not date_debut or not date_fin or date_fin < date_debut:
            flash("The dates are invalid or the end date is before the start date.", "danger")
        elif not concerts_dans_periode(festival_id, debut, fin):
            flash("The festival dates must include all of its concerts.", "danger")
        else:
            data.update_festival(festival_id, nom, lieu, debut, fin)
            flash("Festival updated.", "success")
            return redirect(url_for("festivals"))
    return render_template(
        "festivals.html",
        festivals=data.get_festivals(),
        festival=festival,
        peut_modifier=True,
    )


@app.route("/festivals/<int:festival_id>/supprimer", methods=["POST"])
@login_required
@role_required("Admin", "Event Manager")
def supprimer_festival(festival_id):
    if data.delete_festival(festival_id):
        flash("Festival deleted.", "success")
    else:
        flash("Festival not found.", "warning")
    return redirect(url_for("festivals"))


@app.route("/concerts", methods=["GET", "POST"])
@login_required
@role_required("Admin", "Event Manager", "Ticket Officer", "Customer")
def concerts():
    peut_modifier = g.user["role"] in ("Admin", "Event Manager")
    if request.method == "POST":
        if not peut_modifier:
            abort(403)
        titre = request.form.get("titre", "").strip()
        date_concert = request.form.get("date", "").strip()
        heure = request.form.get("heure", "").strip()
        salle = request.form.get("salle", "").strip()
        festival_id = identifiant_formulaire("festival_id")
        artistes_ids = request.form.getlist("artistes")
        if not formulaire_valide(["titre", "date", "heure", "salle"]) or not festival_id:
            flash("All fields are required.", "danger")
        elif not date_valide(date_concert):
            flash("The concert date is invalid.", "danger")
        elif not heure_valide(heure):
            flash("The concert time is invalid.", "danger")
        elif not data.get_festival_by_id(festival_id):
            flash("The selected festival does not exist.", "danger")
        elif not artistes_valides(artistes_ids):
            flash("The selection contains a missing artist or an invalid value.", "danger")
        elif not (
            data.get_festival_by_id(festival_id)["date_debut"]
            <= date_concert
            <= data.get_festival_by_id(festival_id)["date_fin"]
        ):
            flash("The concert date must fall within the festival dates.", "danger")
        else:
            data.add_concert(festival_id, titre, date_concert, heure, salle, artistes_ids)
            flash("Concert added.", "success")
            return redirect(url_for("concerts"))
    return render_template(
        "concerts.html",
        concerts=data.get_concerts(),
        festivals=data.get_festivals(),
        artistes=data.get_artists(),
        concert=None,
        peut_modifier=peut_modifier,
    )


def int_or_none(valeur):
    try:
        return int(valeur)
    except (TypeError, ValueError):
        return None


@app.route("/concerts/<int:concert_id>/modifier", methods=["GET", "POST"])
@login_required
@role_required("Admin", "Event Manager")
def modifier_concert(concert_id):
    concert = data.get_concert_by_id(concert_id)
    if concert is None:
        abort(404)
    if request.method == "POST":
        titre = request.form.get("titre", "").strip()
        date_concert = request.form.get("date", "").strip()
        heure = request.form.get("heure", "").strip()
        salle = request.form.get("salle", "").strip()
        festival_id = identifiant_formulaire("festival_id")
        artistes_ids = request.form.getlist("artistes")
        if not formulaire_valide(["titre", "date", "heure", "salle"]) or not festival_id:
            flash("All fields are required.", "danger")
        elif not date_valide(date_concert):
            flash("The concert date is invalid.", "danger")
        elif not heure_valide(heure):
            flash("The concert time is invalid.", "danger")
        elif not data.get_festival_by_id(festival_id):
            flash("The selected festival does not exist.", "danger")
        elif not artistes_valides(artistes_ids):
            flash("The selection contains a missing artist or an invalid value.", "danger")
        elif not (
            data.get_festival_by_id(festival_id)["date_debut"]
            <= date_concert
            <= data.get_festival_by_id(festival_id)["date_fin"]
        ):
            flash("The concert date must fall within the festival dates.", "danger")
        else:
            data.update_concert(concert_id, festival_id, titre, date_concert, heure, salle, artistes_ids)
            flash("Concert updated.", "success")
            return redirect(url_for("concerts"))
    return render_template(
        "concerts.html",
        concerts=data.get_concerts(),
        festivals=data.get_festivals(),
        artistes=data.get_artists(),
        concert=concert,
        peut_modifier=True,
    )


@app.route("/concerts/<int:concert_id>/supprimer", methods=["POST"])
@login_required
@role_required("Admin", "Event Manager")
def supprimer_concert(concert_id):
    if data.delete_concert(concert_id):
        flash("Concert deleted.", "success")
    else:
        flash("Concert not found.", "warning")
    return redirect(url_for("concerts"))


@app.route("/artistes", methods=["GET", "POST"])
@login_required
@role_required("Admin", "Event Manager")
def artists():
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        genre = request.form.get("genre", "").strip()
        pays = request.form.get("pays", "").strip()
        if not formulaire_valide(["nom", "genre", "pays"]):
            flash("All fields are required.", "danger")
        else:
            data.add_artist(nom, genre, pays)
            flash("Artist added.", "success")
            return redirect(url_for("artists"))
    return rendu_formulaire_artiste()


@app.route("/artistes/<int:artist_id>/modifier", methods=["GET", "POST"])
@login_required
@role_required("Admin", "Event Manager")
def modifier_artiste(artist_id):
    artiste = data.get_artist_by_id(artist_id)
    if artiste is None:
        abort(404)
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        genre = request.form.get("genre", "").strip()
        pays = request.form.get("pays", "").strip()
        if not formulaire_valide(["nom", "genre", "pays"]):
            flash("All fields are required.", "danger")
        else:
            data.update_artist(artist_id, nom, genre, pays)
            flash("Artist updated.", "success")
            return redirect(url_for("artists"))
    return rendu_formulaire_artiste(artiste)


@app.route("/artistes/<int:artist_id>/supprimer", methods=["POST"])
@login_required
@role_required("Admin", "Event Manager")
def supprimer_artiste(artist_id):
    if data.delete_artist(artist_id):
        flash("Artist deleted.", "success")
    else:
        flash("Artist not found.", "warning")
    return redirect(url_for("artists"))


@app.route("/tickets", methods=["GET", "POST"])
@login_required
@role_required("Admin", "Ticket Officer", "Customer")
def tickets():
    est_client = g.user["role"] == "Customer"
    if request.method == "POST":
        concert_id = identifiant_formulaire("concert_id")
        type_ticket = request.form.get("type_ticket", "")
        try:
            prix = float(request.form.get("prix", ""))
        except (TypeError, ValueError):
            prix = 0
        user_id = g.user["id"] if est_client else identifiant_formulaire("user_id")
        types_valides = ("Standard", "VIP", "Student")
        if not concert_id or not user_id or not type_ticket or request.form.get("prix", "").strip() == "":
            flash("All fields are required.", "danger")
        elif type_ticket not in types_valides or not isfinite(prix) or prix <= 0:
            flash("The ticket type or price is invalid. Price must be greater than zero.", "danger")
        elif not data.get_concert_by_id(concert_id) or not data.get_user_by_id(user_id):
            flash("The selected concert or user was not found.", "danger")
        else:
            data.add_ticket(concert_id, user_id, type_ticket, prix, date.today().isoformat())
            flash("Ticket recorded successfully.", "success")
            return redirect(url_for("tickets"))

    filtre = request.args.get("concert_id", "").strip()
    tous_les_tickets = data.get_tickets()
    if est_client:
        tous_les_tickets = [ticket for ticket in tous_les_tickets if ticket["user_id"] == g.user["id"]]
    if filtre:
        try:
            filtre_id = int(filtre)
        except ValueError:
            filtre_id = -1
        tous_les_tickets = [ticket for ticket in tous_les_tickets if ticket["concert_id"] == filtre_id]
    return render_template(
        "tickets.html",
        tickets=tous_les_tickets,
        concerts=data.get_concerts(),
        utilisateurs=data.get_users() if not est_client else [],
        filtre=filtre,
        est_client=est_client,
        peut_gerer=g.user["role"] in ("Admin", "Ticket Officer"),
    )


@app.route("/tickets/<int:ticket_id>/supprimer", methods=["POST"])
@login_required
@role_required("Admin", "Ticket Officer")
def supprimer_ticket(ticket_id):
    if data.delete_ticket(ticket_id):
        flash("Ticket deleted.", "success")
    else:
        flash("Ticket not found.", "warning")
    return redirect(url_for("tickets"))


@app.route("/rapports")
@login_required
@role_required("Admin", "Event Manager")
def reports():
    concerts = data.get_concerts()
    festivals = data.get_festivals()
    tickets = data.get_tickets()
    rapport_concerts = []
    for concert in concerts:
        billets = [ticket for ticket in tickets if ticket["concert_id"] == concert["id"]]
        festival = data.get_festival_by_id(concert["festival_id"])
        rapport_concerts.append({
            "concert": concert,
            "festival": festival["nom"] if festival else "Festival deleted",
            "nombre_tickets": len(billets),
            "revenus": sum(ticket["prix"] for ticket in billets),
        })

    rapport_festivals = []
    for festival in festivals:
        ids_concerts = {concert["id"] for concert in concerts if concert["festival_id"] == festival["id"]}
        billets = [ticket for ticket in tickets if ticket["concert_id"] in ids_concerts]
        rapport_festivals.append({
            "festival": festival,
            "nombre_concerts": len(ids_concerts),
            "nombre_tickets": len(billets),
            "revenus": sum(ticket["prix"] for ticket in billets),
        })
    return render_template(
        "reports.html",
        rapport_concerts=rapport_concerts,
        rapport_festivals=rapport_festivals,
        total_tickets=len(tickets),
        revenus_totaux=sum(ticket["prix"] for ticket in tickets),
    )


@app.route("/utilisateurs", methods=["GET", "POST"])
@login_required
@role_required("Admin")
def users():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        nom_complet = request.form.get("nom_complet", "").strip()
        email = request.form.get("email", "").strip()
        role_id = identifiant_formulaire("role_id")
        role = data.get_role_by_id(role_id) if role_id else None
        if not formulaire_valide(["username", "password", "nom_complet", "email"]) or not role:
            flash("All fields are required, and you must choose a valid role.", "danger")
        elif data.get_user_by_username(username):
            flash("That username is already taken.", "danger")
        else:
            data.add_user(username, password, nom_complet, email, role_id)
            flash("User added.", "success")
            return redirect(url_for("users"))
    return render_template("users.html", utilisateurs=data.get_users(), roles=data.get_roles(), edition=None)


@app.route("/utilisateurs/<int:user_id>/modifier", methods=["GET", "POST"])
@login_required
@role_required("Admin")
def modifier_utilisateur(user_id):
    utilisateur = data.get_user_by_id(user_id)
    if utilisateur is None:
        abort(404)
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        nom_complet = request.form.get("nom_complet", "").strip()
        email = request.form.get("email", "").strip()
        role_id = identifiant_formulaire("role_id")
        password = request.form.get("password", "")
        role = data.get_role_by_id(role_id) if role_id else None
        autre_compte = data.get_user_by_username(username)
        if not formulaire_valide(["username", "nom_complet", "email"]) or not role:
            flash("Required fields and the selected role must be valid.", "danger")
        elif autre_compte and autre_compte["id"] != user_id:
            flash("That username is already taken.", "danger")
        else:
            data.update_user(user_id, username, password, nom_complet, email, role_id)
            flash("User updated.", "success")
            return redirect(url_for("users"))
    return render_template("users.html", utilisateurs=data.get_users(), roles=data.get_roles(), edition=utilisateur)


@app.route("/utilisateurs/<int:user_id>/supprimer", methods=["POST"])
@login_required
@role_required("Admin")
def supprimer_utilisateur(user_id):
    if user_id == g.user["id"]:
        flash("You cannot delete your own account while logged in.", "warning")
    elif data.delete_user(user_id):
        flash("User deleted.", "success")
    else:
        flash("User not found.", "warning")
    return redirect(url_for("users"))


@app.errorhandler(403)
def acces_interdit(_erreur):
    return render_template("403.html"), 403


if __name__ == "__main__":
    app.run(debug=True)
