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
    <title>Gestión de Tareas</title>
    <style>
        *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: #f5f5f5;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #111;
        }
        .wrap {
            background: #fff;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 40px 48px;
            max-width: 540px;
            width: 90%;
        }
        h1 { font-size: 1.4rem; font-weight: 600; margin-bottom: 6px; }
        .sub { font-size: 0.9rem; color: #666; margin-bottom: 32px; }
        table { width: 100%; border-collapse: collapse; font-size: 0.875rem; }
        thead th {
            text-align: left;
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #999;
            padding-bottom: 8px;
            border-bottom: 1px solid #e0e0e0;
        }
        tbody td { padding: 10px 0; border-bottom: 1px solid #f0f0f0; color: #333; vertical-align: top; }
        .badge {
            font-size: 0.7rem;
            font-weight: 700;
            padding: 2px 7px;
            border-radius: 4px;
            letter-spacing: 0.04em;
        }
        .post { background: #fff3e8; color: #c2560a; }
        .get  { background: #e8f5e9; color: #2e7d32; }
        code  { font-family: 'SFMono-Regular', Consolas, monospace; font-size: 0.85rem; }
        .btn {
            display: inline-block;
            margin-top: 2px;
            padding: 3px 10px;
            font-size: 0.75rem;
            border-radius: 4px;
            border: 1px solid #d0d0d0;
            background: #fafafa;
            color: #333;
            cursor: pointer;
            text-decoration: none;
            transition: background 0.15s;
        }
        .btn:hover { background: #f0f0f0; }
        /* modal overlay */
        .overlay {
            display: none;
            position: fixed;
            inset: 0;
            background: rgba(0,0,0,0.35);
            z-index: 100;
            align-items: center;
            justify-content: center;
        }
        .overlay.open { display: flex; }
        .modal {
            background: #fff;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 28px 32px;
            width: 320px;
            max-width: 90vw;
            position: relative;
        }
        .modal h2 { font-size: 1rem; font-weight: 600; margin-bottom: 18px; }
        .modal label { font-size: 0.78rem; color: #666; display: block; margin-bottom: 3px; margin-top: 12px; }
        .modal label:first-of-type { margin-top: 0; }
        .modal input {
            width: 100%;
            padding: 6px 9px;
            font-size: 0.85rem;
            border: 1px solid #d8d8d8;
            border-radius: 4px;
            outline: none;
        }
        .modal input:focus { border-color: #aaa; }
        .modal .send {
            margin-top: 14px;
            width: 100%;
            padding: 7px;
            font-size: 0.85rem;
            border: none;
            border-radius: 4px;
            background: #111;
            color: #fff;
            cursor: pointer;
        }
        .modal .send:hover { background: #333; }
        .modal .resp {
            margin-top: 10px;
            padding: 8px 10px;
            font-family: 'SFMono-Regular', Consolas, monospace;
            font-size: 0.78rem;
            background: #f5f5f5;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            white-space: pre-wrap;
            word-break: break-all;
            display: none;
        }
        .close {
            position: absolute;
            top: 10px; right: 14px;
            font-size: 1.1rem;
            background: none;
            border: none;
            cursor: pointer;
            color: #999;
            line-height: 1;
        }
        .close:hover { color: #333; }
        /* modal resultado */
        .result-icon { font-size: 2rem; margin-bottom: 12px; }
        .result-msg {
            font-size: 0.9rem;
            color: #333;
            margin-bottom: 6px;
            line-height: 1.5;
        }
        .result-code {
            font-family: 'SFMono-Regular', Consolas, monospace;
            font-size: 0.78rem;
            background: #f5f5f5;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            padding: 8px 10px;
            white-space: pre-wrap;
            word-break: break-all;
            margin-bottom: 16px;
        }
        .ok-btn {
            width: 100%;
            padding: 8px;
            font-size: 0.85rem;
            border: none;
            border-radius: 4px;
            background: #111;
            color: #fff;
            cursor: pointer;
        }
        .ok-btn:hover { background: #333; }
    </style>
</head>
<body>
    <div class="wrap">
        <h1>Gestión de Tareas</h1>
        <p class="sub">API REST operativa — Flask + SQLite</p>
        <table>
            <thead>
                <tr>
                    <th></th>
                    <th>Método</th>
                    <th>Ruta</th>
                    <th>Descripción</th>
                </tr>
            </thead>
            <tbody>
                <!-- /registro -->
                <tr>
                    <td><button class="btn" onclick="openModal('modal-registro')">Probar</button></td>
                    <td><span class="badge post">POST</span></td>
                    <td><code>/registro</code></td>
                    <td>Registrar usuario</td>
                </tr>
                <!-- /login -->
                <tr>
                    <td><button class="btn" onclick="openModal('modal-login')">Probar</button></td>
                    <td><span class="badge post">POST</span></td>
                    <td><code>/login</code></td>
                    <td>Iniciar sesión</td>
                </tr>

            </tbody>
        </table>
    </div>

    <!-- Modal /registro -->
    <div class="overlay" id="modal-registro" onclick="bgClose(event, 'modal-registro')">
        <div class="modal">
            <button class="close" onclick="closeModal('modal-registro')">&#x2715;</button>
            <h2>POST /registro</h2>
            <label>Usuario</label>
            <input type="text" id="reg-usuario" placeholder="nombre" />
            <label>Contraseña</label>
            <input type="password" id="reg-pass" placeholder="••••••" />
            <button class="send" onclick="enviarRegistro()">Enviar</button>
        </div>
    </div>

    <!-- Modal resultado -->
    <div class="overlay" id="modal-resultado">
        <div class="modal" style="text-align:center">
            <div class="result-icon" id="res-icon"></div>
            <p class="result-msg" id="res-msg"></p>
            <pre class="result-code" id="res-code"></pre>
            <button class="ok-btn" onclick="closeModal('modal-resultado')">OK</button>
        </div>
    </div>

    <!-- Modal /login -->
    <div class="overlay" id="modal-login" onclick="bgClose(event, 'modal-login')">
        <div class="modal">
            <button class="close" onclick="closeModal('modal-login')">&#x2715;</button>
            <h2>POST /login</h2>
            <label>Usuario</label>
            <input type="text" id="log-usuario" placeholder="nombre" />
            <label>Contraseña</label>
            <input type="password" id="log-pass" placeholder="••••••" />
            <button class="send" onclick="enviarLogin()">Enviar</button>
        </div>
    </div>

    <script>
        function id(x) { return document.getElementById(x); }
        function openModal(mid) { id(mid).classList.add('open'); }
        function closeModal(mid) { id(mid).classList.remove('open'); }
        function bgClose(e, mid) { if (e.target === id(mid)) closeModal(mid); }
        function enviarRegistro() {
            post('/registro', {usuario: id('reg-usuario').value, 'contraseña': id('reg-pass').value}, 'modal-registro');
        }
        function enviarLogin() {
            post('/login', {usuario: id('log-usuario').value, 'contraseña': id('log-pass').value}, 'modal-login');
        }
        function post(url, body, fromModal) {
            closeModal(fromModal);
            fetch(url, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body)
            })
            .then(function(r) {
                return r.json().then(function(d) { return { status: r.status, data: d }; });
            })
            .then(function(r) {
                var ok = r.status >= 200 && r.status < 300;
                id('res-icon').textContent = ok ? '\u2705' : '\u274C';
                id('res-msg').textContent = r.data.mensaje || r.data.error || '';
                id('res-code').textContent = r.status + ' ' + JSON.stringify(r.data, null, 2);
                openModal('modal-resultado');
            })
            .catch(function(e) {
                id('res-icon').textContent = '\u274C';
                id('res-msg').textContent = 'Error de red';
                id('res-code').textContent = e.message;
                openModal('modal-resultado');
            });
        }
    </script>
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
