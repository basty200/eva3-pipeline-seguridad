"""
SecureDev - App de Productos (VERSION CORREGIDA Y SEGURA)
-----------------------------------------------------------
Esta es la version que Jenkins construye, prueba y despliega.
Cada correccion esta comentada y referenciada a la vulnerabilidad
original encontrada en codigo_original_vulnerable/app_vulnerable.py
"""

import os
import sqlite3

from flask import Flask, request, render_template, g
from flask_wtf import CSRFProtect
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from markupsafe import escape

app = Flask(__name__)

# CORRECCION 1 (era VULNERABILIDAD 1 - CWE-798):
# La clave secreta ya no esta hardcodeada. Se lee desde una variable de
# entorno y si no existe se genera una aleatoria en tiempo de ejecucion.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", os.urandom(32).hex())

# CORRECCION (CSRF - OWASP A01:2021 Broken Access Control / falta de proteccion CSRF):
# Se activa CSRFProtect de Flask-WTF para todos los formularios POST.
csrf = CSRFProtect(app)

DATABASE = os.environ.get("DATABASE_PATH", "productos.db")

REQUEST_COUNTER = Counter(
    "secure_dev_requests_total", "Total de requests recibidas", ["endpoint"]
)


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db


@app.teardown_appcontext
def close_db(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute(
        "CREATE TABLE IF NOT EXISTS productos (id INTEGER PRIMARY KEY, nombre TEXT, precio REAL)"
    )
    db.execute("DELETE FROM productos")
    db.executemany(
        "INSERT INTO productos (nombre, precio) VALUES (?, ?)",
        [("Notebook", 450000), ("Mouse", 8990), ("Teclado", 15990)],
    )
    db.commit()


@app.route("/")
def home():
    REQUEST_COUNTER.labels(endpoint="home").inc()
    return render_template("index.html")


# CORRECCION 2 (era VULNERABILIDAD 2 - SQL Injection / CWE-89):
# El parametro de busqueda ahora se pasa como parametro ligado (placeholder "?"),
# nunca se concatena dentro del string SQL.
@app.route("/buscar")
def buscar():
    REQUEST_COUNTER.labels(endpoint="buscar").inc()
    nombre = request.args.get("nombre", "")
    db = get_db()
    cursor = db.execute(
        "SELECT id, nombre, precio FROM productos WHERE nombre LIKE ?",
        (f"%{nombre}%",),
    )
    resultados = cursor.fetchall()
    return render_template("buscar.html", resultados=resultados, termino=nombre)


# CORRECCION 3 (era VULNERABILIDAD 3 - XSS / CWE-79):
# Se usa render_template (Jinja2) con autoescape activado por defecto y NUNCA
# se usa el filtro |safe sobre entrada de usuario. Ademas se aplica escape()
# explicito antes de guardar, como defensa en profundidad.
comentarios = []


@app.route("/comentar", methods=["GET", "POST"])
def comentar():
    REQUEST_COUNTER.labels(endpoint="comentar").inc()
    if request.method == "POST":
        texto = request.form.get("comentario", "")
        comentarios.append(str(escape(texto)))
    return render_template("comentarios.html", comentarios=comentarios)


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


@app.route("/healthz")
def healthz():
    return {"status": "ok"}, 200


if __name__ == "__main__":
    with app.app_context():
        init_db()
    # CORRECCION 4 (era VULNERABILIDAD 4 - Debug mode / CWE-489):
    # debug se controla por variable de entorno y por defecto es False.
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=5000, debug=debug_mode)
