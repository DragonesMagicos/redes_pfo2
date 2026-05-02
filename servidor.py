import sqlite3
import os
from flask import Flask, request, jsonify, render_template_string
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

DATABASE = "tareas.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT UNIQUE NOT NULL,
                contrasena_hash TEXT NOT NULL
            )
            """
        )
        conn.commit()


# ── POST /registro ─────────────────────────────────────────────────────────────

@app.route("/registro", methods=["POST"])
def registro():
    datos = request.get_json(silent=True)
    if not datos or "usuario" not in datos or "contraseña" not in datos:
        return jsonify({"error": "Se requieren los campos 'usuario' y 'contraseña'"}), 400

    usuario = datos["usuario"].strip()
    contrasena = datos["contraseña"]

    if not usuario or not contrasena:
        return jsonify({"error": "El usuario y la contraseña no pueden estar vacíos"}), 400

    contrasena_hash = generate_password_hash(contrasena)

    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO usuarios (usuario, contrasena_hash) VALUES (?, ?)",
                (usuario, contrasena_hash),
            )
            conn.commit()
        return jsonify({"mensaje": f"Usuario '{usuario}' registrado exitosamente"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "El nombre de usuario ya existe"}), 409


# ── POST /login ────────────────────────────────────────────────────────────────

@app.route("/login", methods=["POST"])
def login():
    datos = request.get_json(silent=True)
    if not datos or "usuario" not in datos or "contraseña" not in datos:
        return jsonify({"error": "Se requieren los campos 'usuario' y 'contraseña'"}), 400

    usuario = datos["usuario"].strip()
    contrasena = datos["contraseña"]

    with get_db() as conn:
        fila = conn.execute(
            "SELECT contrasena_hash FROM usuarios WHERE usuario = ?", (usuario,)
        ).fetchone()

    if fila is None or not check_password_hash(fila["contrasena_hash"], contrasena):
        return jsonify({"error": "Credenciales inválidas"}), 401

    return jsonify({"mensaje": f"Bienvenido, {usuario}. Inicio de sesión exitoso"}), 200


# ── GET /tareas ────────────────────────────────────────────────────────────────

BIENVENIDA_HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Sistema de Gestión de Tareas</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #e0e0e0;
        }
        .card {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 16px;
            padding: 48px 56px;
            max-width: 560px;
            width: 90%;
            text-align: center;
            backdrop-filter: blur(12px);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        }
        .icon { font-size: 3.5rem; margin-bottom: 20px; }
        h1 { font-size: 2rem; margin-bottom: 12px; color: #ffffff; }
        p { font-size: 1rem; line-height: 1.6; color: #b0b8c8; margin-bottom: 24px; }
        .endpoints {
            text-align: left;
            background: rgba(0, 0, 0, 0.25);
            border-radius: 10px;
            padding: 20px 24px;
            margin-top: 8px;
        }
        .endpoints h2 { font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.1em;
                        color: #7ec8e3; margin-bottom: 14px; }
        .endpoint { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
        .method { font-size: 0.75rem; font-weight: 700; padding: 3px 8px; border-radius: 5px;
                  min-width: 52px; text-align: center; }
        .post { background: #f97316; color: #fff; }
        .get  { background: #22c55e; color: #fff; }
        .path { font-family: monospace; font-size: 0.9rem; color: #e2e8f0; }
    </style>
</head>
<body>
    <div class="card">
        <div class="icon">✅</div>
        <h1>Sistema de Gestión de Tareas</h1>
        <p>API REST operativa. Registrate e iniciá sesión para comenzar a gestionar tus tareas.</p>
        <div class="endpoints">
            <h2>Endpoints disponibles</h2>
            <div class="endpoint">
                <span class="method post">POST</span>
                <span class="path">/registro</span>
            </div>
            <div class="endpoint">
                <span class="method post">POST</span>
                <span class="path">/login</span>
            </div>
            <div class="endpoint">
                <span class="method get">GET</span>
                <span class="path">/tareas</span>
            </div>
        </div>
    </div>
</body>
</html>
"""


@app.route("/tareas", methods=["GET"])
def tareas():
    return render_template_string(BIENVENIDA_HTML)


# ── Arranque ───────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
