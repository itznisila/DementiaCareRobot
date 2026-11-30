from datetime import datetime
from pathlib import Path
import sqlite3

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .robot_service import rewind_memory


BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "caregiver.db"


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY="change-this-in-production",
        DATABASE=str(DATABASE),
    )
    if test_config:
        app.config.update(test_config)

    init_database(app)

    @app.teardown_appcontext
    def close_database(_exception=None):
        database = g.pop("database", None)
        if database is not None:
            database.close()

    @app.context_processor
    def inject_current_year():
        return {"current_year": datetime.now().year}

    @app.route("/")
    def index():
        if session.get("caregiver_id"):
            return redirect(url_for("dashboard"))
        return render_template("landing.html")

    @app.route("/register", methods=("GET", "POST"))
    def register():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not name or not email or len(password) < 8:
                flash("Please provide a name, email, and password of at least 8 characters.", "error")
            else:
                try:
                    database = get_database()
                    database.execute(
                        "INSERT INTO caregivers (name, email, password_hash) VALUES (?, ?, ?)",
                        (name, email, generate_password_hash(password)),
                    )
                    database.commit()
                    flash("Account created. You can now sign in.", "success")
                    return redirect(url_for("login"))
                except sqlite3.IntegrityError:
                    flash("An account with that email already exists.", "error")
        return render_template("register.html")

    @app.route("/login", methods=("GET", "POST"))
    def login():
        if request.method == "POST":
            caregiver = get_database().execute(
                "SELECT * FROM caregivers WHERE email = ?", (request.form.get("email", "").strip().lower(),)
            ).fetchone()
            if caregiver and check_password_hash(caregiver["password_hash"], request.form.get("password", "")):
                session.clear()
                session["caregiver_id"] = caregiver["id"]
                return redirect(url_for("dashboard"))
            flash("Email or password is incorrect.", "error")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("index"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        database = get_database()
        reminders = database.execute(
            "SELECT * FROM reminders WHERE caregiver_id = ? ORDER BY due_time LIMIT 5", (session["caregiver_id"],)
        ).fetchall()
        memories = database.execute(
            "SELECT * FROM memories WHERE caregiver_id = ? ORDER BY created_at DESC LIMIT 3", (session["caregiver_id"],)
        ).fetchall()
        return render_template("dashboard.html", reminders=reminders, memories=memories)

    @app.route("/memory", methods=("GET", "POST"))
    @login_required
    def memory():
        database = get_database()
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            story = request.form.get("story", "").strip()
            if title and story:
                database.execute(
                    "INSERT INTO memories (caregiver_id, title, story) VALUES (?, ?, ?)",
                    (session["caregiver_id"], title, story),
                )
                database.commit()
                flash("Memory saved for the rewinding system.", "success")
                return redirect(url_for("memory"))
            flash("Add a title and story before saving.", "error")
        memories = database.execute(
            "SELECT * FROM memories WHERE caregiver_id = ? ORDER BY created_at DESC", (session["caregiver_id"],)
        ).fetchall()
        return render_template("memory.html", memories=memories)

    @app.post("/memory/rewind")
    @login_required
    def rewind():
        prompt = request.form.get("prompt", "").strip()
        if not prompt:
            flash("Enter a memory topic to rewind.", "error")
        else:
            result = rewind_memory(prompt)
            flash(result, "success")
        return redirect(url_for("memory"))

    @app.route("/reminders", methods=("GET", "POST"))
    @login_required
    def reminders():
        database = get_database()
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            due_time = request.form.get("due_time", "").strip()
            category = request.form.get("category", "Routine").strip()
            if title and due_time:
                database.execute(
                    "INSERT INTO reminders (caregiver_id, title, category, due_time) VALUES (?, ?, ?, ?)",
                    (session["caregiver_id"], title, category, due_time),
                )
                database.commit()
                flash("Reminder added to the daily routine.", "success")
                return redirect(url_for("reminders"))
            flash("Add a reminder title and time.", "error")
        items = database.execute(
            "SELECT * FROM reminders WHERE caregiver_id = ? ORDER BY due_time", (session["caregiver_id"],)
        ).fetchall()
        return render_template("reminders.html", reminders=items)

    @app.post("/reminders/<int:reminder_id>/toggle")
    @login_required
    def toggle_reminder(reminder_id):
        database = get_database()
        database.execute(
            "UPDATE reminders SET completed = CASE completed WHEN 0 THEN 1 ELSE 0 END "
            "WHERE id = ? AND caregiver_id = ?", (reminder_id, session["caregiver_id"]),
        )
        database.commit()
        return redirect(url_for("reminders"))

    return app


def get_database():
    if "database" not in g:
        g.database = sqlite3.connect(current_app().config["DATABASE"])
        g.database.row_factory = sqlite3.Row
    return g.database


def current_app():
    from flask import current_app as flask_current_app
    return flask_current_app


def init_database(app):
    with sqlite3.connect(app.config["DATABASE"]) as database:
        database.executescript((BASE_DIR / "schema.sql").read_text(encoding="utf-8"))


def login_required(view):
    from functools import wraps

    @wraps(view)
    def wrapped_view(**kwargs):
        if "caregiver_id" not in session:
            return redirect(url_for("login"))
        return view(**kwargs)

    return wrapped_view

