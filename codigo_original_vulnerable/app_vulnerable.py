"""
SecureDev - App de Productos (VERSION ORIGINAL CON VULNERABILIDADES)
----------------------------------------------------------------------
Este archivo representa el "código vulnerable proporcionado" del caso.
NO se despliega: se usa solo como evidencia de la auditoria inicial.
La version corregida esta en app/app.py
"""

from flask import Flask, request, render_template_string, g
import sqlite3

app = Flask(__name__)

# VULNERABILIDAD 1: Secret key hardcodeada y debil (CWE-798: Use of Hard-coded Credentials)
app.config["SECRET_KEY"] = "12345"

DATABASE = "productos.db"


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db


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
    return "<h1>SecureDev - Catalogo de Productos</h1><a href='/buscar'>Buscar producto</a>"


# VULNERABILIDAD 2: SQL Injection (CWE-89 / OWASP A03:2021 - Injection)
# El parametro "nombre" se concatena directamente en la consulta SQL.
@app.route("/buscar")
def buscar():
    nombre = request.args.get("nombre", "")
    db = get_db()
    query = "SELECT id, nombre, precio FROM productos WHERE nombre LIKE '%" + nombre + "%'"
    cursor = db.execute(query)
    resultados = cursor.fetchall()
    return {"resultados": resultados, "query_ejecutada": query}


# VULNERABILIDAD 3: Cross-Site Scripting (XSS) reflejado (CWE-79 / OWASP A03:2021)
# El comentario del usuario se renderiza sin escapar usando render_template_string
# y ademas se construye el HTML por concatenacion de strings.
comentarios = []


@app.route("/comentar", methods=["GET", "POST"])
def comentar():
    if request.method == "POST":
        texto = request.form.get("comentario", "")
        comentarios.append(texto)
    html = "<h2>Comentarios</h2><ul>"
    for c in comentarios:
        html += "<li>" + c + "</li>"  # se inyecta HTML/JS sin escapar
    html += "</ul><form method='POST'><input name='comentario'><button>Enviar</button></form>"
    return render_template_string(html)


if __name__ == "__main__":
    init_db()
    # VULNERABILIDAD 4: Debug mode activo en un entorno expuesto (CWE-489)
    # debug=True expone el debugger interactivo de Werkzeug (RCE potencial).
    app.run(host="0.0.0.0", port=5000, debug=True)
