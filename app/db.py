"""
Capa de datos: SQLite con la biblioteca estándar `sqlite3`.
Cada función recibe la conexión, así en los tests podemos usar una base en memoria.
"""
import sqlite3
from pathlib import Path

RUTA_DB = Path(__file__).resolve().parent.parent / "tareas.db"

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    email         TEXT UNIQUE NOT NULL,
    hash_password TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tareas (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
    titulo     TEXT NOT NULL,
    descripcion TEXT DEFAULT '',
    completada INTEGER NOT NULL DEFAULT 0,
    creada     TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def conectar(ruta: str | Path = RUTA_DB) -> sqlite3.Connection:
    conexion = sqlite3.connect(ruta, check_same_thread=False)
    conexion.row_factory = sqlite3.Row  # permite leer filas como diccionarios
    conexion.executescript(ESQUEMA)
    return conexion


# ---------- Usuarios ----------
def crear_usuario(db, email: str, hash_password: str) -> int:
    cursor = db.execute("INSERT INTO usuarios (email, hash_password) VALUES (?, ?)", (email, hash_password))
    db.commit()
    return cursor.lastrowid


def buscar_usuario(db, email: str):
    return db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()


# ---------- Tareas ----------
# Siempre filtramos por usuario_id: cada persona ve SOLO sus tareas.
def listar_tareas(db, usuario_id: int, completada: bool | None = None):
    sql, params = "SELECT * FROM tareas WHERE usuario_id = ?", [usuario_id]
    if completada is not None:
        sql += " AND completada = ?"
        params.append(int(completada))
    return [dict(f) for f in db.execute(sql + " ORDER BY id", params).fetchall()]


def obtener_tarea(db, usuario_id: int, tarea_id: int):
    fila = db.execute("SELECT * FROM tareas WHERE id = ? AND usuario_id = ?", (tarea_id, usuario_id)).fetchone()
    return dict(fila) if fila else None


def crear_tarea(db, usuario_id: int, titulo: str, descripcion: str) -> dict:
    cursor = db.execute(
        "INSERT INTO tareas (usuario_id, titulo, descripcion) VALUES (?, ?, ?)",
        (usuario_id, titulo, descripcion),
    )
    db.commit()
    return obtener_tarea(db, usuario_id, cursor.lastrowid)


def actualizar_tarea(db, usuario_id: int, tarea_id: int, cambios: dict):
    if cambios:
        # Las claves vienen de un modelo Pydantic con campos fijos, nunca del usuario directamente
        columnas = ", ".join(f"{campo} = ?" for campo in cambios)
        valores = [int(v) if isinstance(v, bool) else v for v in cambios.values()]
        db.execute(f"UPDATE tareas SET {columnas} WHERE id = ? AND usuario_id = ?", (*valores, tarea_id, usuario_id))
        db.commit()
    return obtener_tarea(db, usuario_id, tarea_id)


def borrar_tarea(db, usuario_id: int, tarea_id: int) -> bool:
    cursor = db.execute("DELETE FROM tareas WHERE id = ? AND usuario_id = ?", (tarea_id, usuario_id))
    db.commit()
    return cursor.rowcount > 0
