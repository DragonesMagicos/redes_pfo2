# PFO 2 — Sistema de Gestión de Tareas con API y Base de Datos

API REST construida con **Flask** y **SQLite** que permite registrar usuarios, iniciar sesión y acceder a una página de bienvenida de tareas.

---

## Requisitos previos

- Python 3.8 o superior
- pip

---

## Instalación

```bash
# 1. Clonar / descargar el repositorio y entrar a la carpeta
cd "Nueva carpeta"

# 2. (Recomendado) Crear un entorno virtual
python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

# 3. Instalar dependencias
pip install flask
```

> `werkzeug` (usado para el hashing de contraseñas) se instala automáticamente como dependencia de Flask.

---

## Ejecución del servidor

```bash
python servidor.py
```

El servidor arrancará en `http://127.0.0.1:5000` en modo *debug*.  
La base de datos `tareas.db` se crea automáticamente en la primera ejecución.

---

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/registro` | Registra un nuevo usuario |
| `POST` | `/login` | Inicia sesión con credenciales |
| `GET` | `/tareas` | Muestra la página HTML de bienvenida |

---

## Cómo probarlo

### Usando curl

**Registrar un usuario**
```bash
curl -X POST http://127.0.0.1:5000/registro \
     -H "Content-Type: application/json" \
     -d "{\"usuario\": \"ana\", \"contraseña\": \"1234\"}"
```

Respuesta esperada (201):
```json
{"mensaje": "Usuario 'ana' registrado exitosamente"}
```

---

**Iniciar sesión**
```bash
curl -X POST http://127.0.0.1:5000/login \
     -H "Content-Type: application/json" \
     -d "{\"usuario\": \"ana\", \"contraseña\": \"1234\"}"
```

Respuesta esperada (200):
```json
{"mensaje": "Bienvenido, ana. Inicio de sesión exitoso"}
```

---

**Ver la página de bienvenida**
```bash
curl http://127.0.0.1:5000/tareas
```

O simplemente abrí `http://127.0.0.1:5000/tareas` en el navegador.

---

### Usando Postman / Thunder Client

1. Crear una petición `POST` a `http://127.0.0.1:5000/registro`.
2. En la pestaña **Body → raw → JSON** pegar:
   ```json
   {
     "usuario": "ana",
     "contraseña": "1234"
   }
   ```
3. Enviar y verificar la respuesta `201`.
4. Repetir para `/login` con las mismas credenciales; esperar `200`.
5. Abrir `/tareas` con `GET` o desde el navegador.

---

## Respuestas Conceptuales

### ¿Por qué hashear contraseñas?

Almacenar contraseñas en texto plano es una vulnerabilidad crítica (OWASP A02 – Cryptographic Failures). Si la base de datos es comprometida, el atacante obtiene acceso inmediato a todas las cuentas —y a cualquier otro servicio donde el usuario reutilice la misma contraseña.

El **hashing** (con algoritmos como `pbkdf2:sha256` de Werkzeug o `bcrypt`) transforma la contraseña en un valor irreversible. Incluso con la base de datos en manos de un atacante, recuperar la contraseña original requeriría un ataque de fuerza bruta costosísimo. Además, se agrega un **salt** aleatorio por usuario, lo que inutiliza las tablas precomputadas (*rainbow tables*).

### Ventajas de usar SQLite en este proyecto

| Ventaja | Detalle |
|---------|---------|
| **Sin servidor** | No requiere instalar ni configurar un motor de base de datos separado. |
| **Portabilidad** | Toda la base de datos es un único archivo (`tareas.db`), fácil de copiar o versionar. |
| **Integrado en Python** | El módulo `sqlite3` viene en la biblioteca estándar; sin dependencias extra. |
| **Suficiente para el alcance** | Para un proyecto académico con pocos usuarios, SQLite ofrece rendimiento más que adecuado. |
| **Ideal para prototipado** | Permite concentrarse en la lógica de la aplicación sin configurar infraestructura. |
