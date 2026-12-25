"""Flask application entry point for TaskFlow."""

import os
import secrets
from datetime import datetime
from pathlib import Path

from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)

app = Flask(__name__, instance_path=str(INSTANCE_DIR))
app.config.update(
    MAX_CONTENT_LENGTH=64 * 1024,
    SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
    SQLALCHEMY_DATABASE_URI=os.environ.get(
        "DATABASE_URL", f"sqlite:///{INSTANCE_DIR / 'taskflow.db'}"
    ),
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "false").lower() == "true",
)
db = SQLAlchemy(app)
csrf = CSRFProtect(app)


class Usuario(db.Model):
    """Application user."""

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    tareas = db.relationship("Tarea", backref="autor", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Tarea(db.Model):
    """A task owned by one user."""

    id = db.Column(db.Integer, primary_key=True)
    texto = db.Column(db.String(200), nullable=False)
    completada = db.Column(db.Boolean, default=False, nullable=False)
    fecha_vencimiento = db.Column(db.Date, nullable=True)
    prioridad = db.Column(db.String(10), default="Media", nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)


@app.cli.command("init-db")
def init_db():
    """Create missing tables without deleting existing records."""
    db.create_all()


@app.after_request
def protect_response(response):
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self' https://cdn.jsdelivr.net/npm/sortablejs@1.15.6/Sortable.min.js; "
        "frame-ancestors 'none'; base-uri 'none'; form-action 'self'; object-src 'none'"
    )
    return response


def current_user_id():
    return session.get("user_id")


def parse_task_date(value):
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise ValueError("Fecha no válida.")
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        raise ValueError("La fecha debe tener el formato YYYY-MM-DD.") from None


def serialize_tasks(tasks):
    return jsonify(
        tareas=[
            {
                "id": task.id,
                "texto": task.texto,
                "completada": task.completada,
                "fecha_vencimiento": (
                    task.fecha_vencimiento.isoformat()
                    if task.fecha_vencimiento
                    else None
                ),
                "prioridad": task.prioridad,
            }
            for task in tasks
        ]
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        user = Usuario.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session.clear()
            session["user_id"] = user.id
            session["username"] = user.username
            return redirect(url_for("index"))
        flash("Usuario o contraseña incorrectos.")
    return render_template("login.html")


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        if not username or len(username) > 80 or len(password) < 12:
            flash("Usa un nombre de usuario y una contraseña de al menos 12 caracteres.")
            return redirect(url_for("registro"))
        if Usuario.query.filter_by(username=username).first():
            flash("El nombre de usuario ya existe.")
            return redirect(url_for("registro"))
        user = Usuario(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Registro exitoso. Por favor, inicia sesión.")
        return redirect(url_for("login"))
    return render_template("registro.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def index():
    if not current_user_id():
        return redirect(url_for("login"))
    return render_template("index.html", username=session.get("username"))


@app.route("/api/tareas")
def obtener_tareas():
    if not current_user_id():
        return jsonify(error="No autorizado"), 401

    query = Tarea.query.filter_by(user_id=current_user_id())
    filtro = request.args.get("filtro", "todos")
    if filtro == "completadas":
        query = query.filter_by(completada=True)
    elif filtro == "pendientes":
        query = query.filter_by(completada=False)

    orden = request.args.get("orden", "defecto")
    if orden == "prioridad":
        query = query.order_by(
            db.case(
                (Tarea.prioridad == "Alta", 1),
                (Tarea.prioridad == "Media", 2),
                (Tarea.prioridad == "Baja", 3),
                else_=4,
            )
        )
    elif orden == "fecha":
        query = query.order_by(Tarea.fecha_vencimiento.asc())
    else:
        query = query.order_by(Tarea.id.desc())
    return serialize_tasks(query.all())


@app.route("/api/agregar", methods=["POST"])
def agregar():
    if not current_user_id():
        return jsonify(error="No autorizado"), 401
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("tarea"), str):
        return jsonify(error="Se requiere una tarea en formato de texto."), 400
    texto = data["tarea"].strip()
    prioridad = data.get("prioridad", "Media")
    if not texto or len(texto) > 200:
        return jsonify(error="La tarea debe tener entre 1 y 200 caracteres."), 400
    if prioridad not in ("Alta", "Media", "Baja"):
        return jsonify(error="Prioridad no válida."), 400
    try:
        due_date = parse_task_date(data.get("fecha"))
    except ValueError as error:
        return jsonify(error=str(error)), 400

    task = Tarea(
        texto=texto,
        user_id=current_user_id(),
        fecha_vencimiento=due_date,
        prioridad=prioridad,
    )
    db.session.add(task)
    db.session.commit()
    return obtener_tareas(), 201


@app.route("/api/completar/<int:task_id>", methods=["POST"])
def completar(task_id):
    if not current_user_id():
        return jsonify(error="No autorizado"), 401
    task = Tarea.query.filter_by(id=task_id, user_id=current_user_id()).first_or_404()
    task.completada = not task.completada
    db.session.commit()
    return obtener_tareas()


@app.route("/api/eliminar/<int:task_id>", methods=["POST"])
def eliminar(task_id):
    if not current_user_id():
        return jsonify(error="No autorizado"), 401
    task = Tarea.query.filter_by(id=task_id, user_id=current_user_id()).first_or_404()
    db.session.delete(task)
    db.session.commit()
    return obtener_tareas()


@app.route("/api/editar/<int:task_id>", methods=["POST"])
def editar(task_id):
    if not current_user_id():
        return jsonify(error="No autorizado"), 401
    task = Tarea.query.filter_by(id=task_id, user_id=current_user_id()).first_or_404()
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("texto"), str):
        return jsonify(error="Se requiere una tarea en formato de texto."), 400
    texto = data["texto"].strip()
    prioridad = data.get("prioridad", task.prioridad)
    if not texto or len(texto) > 200:
        return jsonify(error="La tarea debe tener entre 1 y 200 caracteres."), 400
    if prioridad not in ("Alta", "Media", "Baja"):
        return jsonify(error="Prioridad no válida."), 400
    try:
        due_date = parse_task_date(data["fecha"]) if "fecha" in data else task.fecha_vencimiento
    except ValueError as error:
        return jsonify(error=str(error)), 400
    task.texto = texto
    task.prioridad = prioridad
    task.fecha_vencimiento = due_date
    db.session.commit()
    return obtener_tareas()


if __name__ == "__main__":
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true",
    )
