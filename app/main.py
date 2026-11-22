"""
API REST de Tareas con FastAPI + JWT
====================================
Ejecutar:   uvicorn app.main:app --reload
Documentación interactiva:  http://127.0.0.1:8000/docs

Endpoints
  POST   /auth/registro        crear cuenta
  POST   /auth/login           obtener token (formulario OAuth2: username + password)
  GET    /tareas               listar mis tareas (?completada=true|false)
  POST   /tareas               crear tarea
  GET    /tareas/{id}          ver una tarea
  PATCH  /tareas/{id}          modificar título, descripción o estado
  DELETE /tareas/{id}          borrar tarea
"""
import sqlite3

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from . import db as repo
from .modelos import Tarea, TareaActualizar, TareaCrear, Token, UsuarioCrear
from .seguridad import crear_token, hashear_password, leer_token, verificar_password

app = FastAPI(
    title="API de Tareas",
    description="API REST con autenticación JWT. Proyecto de portfolio.",
    version="1.0.0",
)
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")

_conexion = None


def obtener_db() -> sqlite3.Connection:
    """Dependencia: entrega la conexión a la base (en los tests se reemplaza)."""
    global _conexion
    if _conexion is None:
        _conexion = repo.conectar()
    return _conexion


def usuario_actual(token: str = Depends(oauth2), db=Depends(obtener_db)):
    """Dependencia: valida el token y devuelve el usuario. Si falla, responde 401."""
    email = leer_token(token)
    usuario = repo.buscar_usuario(db, email) if email else None
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o vencido. Iniciá sesión de nuevo.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return usuario


@app.get("/", tags=["General"])
def inicio():
    return {"mensaje": "API de Tareas funcionando. Mirá la documentación en /docs"}


# ---------- Autenticación ----------
@app.post("/auth/registro", status_code=status.HTTP_201_CREATED, tags=["Autenticación"])
def registrar(datos: UsuarioCrear, db=Depends(obtener_db)):
    if repo.buscar_usuario(db, datos.email):
        raise HTTPException(status.HTTP_409_CONFLICT, "Ya existe una cuenta con ese email")
    repo.crear_usuario(db, datos.email, hashear_password(datos.password))
    return {"mensaje": "Cuenta creada", "email": datos.email}


@app.post("/auth/login", response_model=Token, tags=["Autenticación"])
def login(form: OAuth2PasswordRequestForm = Depends(), db=Depends(obtener_db)):
    usuario = repo.buscar_usuario(db, form.username)
    # Mismo mensaje para email o contraseña incorrectos: no damos pistas a un atacante
    if not usuario or not verificar_password(form.password, usuario["hash_password"]):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Email o contraseña incorrectos")
    return {"access_token": crear_token(usuario["email"]), "token_type": "bearer"}


# ---------- Tareas ----------
@app.get("/tareas", response_model=list[Tarea], tags=["Tareas"])
def listar(completada: bool | None = None, usuario=Depends(usuario_actual), db=Depends(obtener_db)):
    return repo.listar_tareas(db, usuario["id"], completada)


@app.post("/tareas", response_model=Tarea, status_code=status.HTTP_201_CREATED, tags=["Tareas"])
def crear(datos: TareaCrear, usuario=Depends(usuario_actual), db=Depends(obtener_db)):
    return repo.crear_tarea(db, usuario["id"], datos.titulo, datos.descripcion)


def _tarea_o_404(db, usuario_id, tarea_id):
    tarea = repo.obtener_tarea(db, usuario_id, tarea_id)
    if tarea is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No existe la tarea {tarea_id}")
    return tarea


@app.get("/tareas/{tarea_id}", response_model=Tarea, tags=["Tareas"])
def ver(tarea_id: int, usuario=Depends(usuario_actual), db=Depends(obtener_db)):
    return _tarea_o_404(db, usuario["id"], tarea_id)


@app.patch("/tareas/{tarea_id}", response_model=Tarea, tags=["Tareas"])
def actualizar(tarea_id: int, datos: TareaActualizar, usuario=Depends(usuario_actual), db=Depends(obtener_db)):
    _tarea_o_404(db, usuario["id"], tarea_id)
    cambios = datos.model_dump(exclude_unset=True)  # solo los campos que se enviaron
    return repo.actualizar_tarea(db, usuario["id"], tarea_id, cambios)


@app.delete("/tareas/{tarea_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Tareas"])
def borrar(tarea_id: int, usuario=Depends(usuario_actual), db=Depends(obtener_db)):
    if not repo.borrar_tarea(db, usuario["id"], tarea_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No existe la tarea {tarea_id}")
