"""
Modelos Pydantic: definen y VALIDAN la forma de los datos que entran y salen de la API.
Si alguien manda un título vacío, FastAPI responde 422 automáticamente.
"""
from pydantic import BaseModel, Field


class UsuarioCrear(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", examples=["ana@correo.com"])
    password: str = Field(min_length=8, examples=["unaClaveSegura123"])


class Token(BaseModel):
    access_token: str
    token_type: str


class TareaCrear(BaseModel):
    titulo: str = Field(min_length=1, max_length=120, examples=["Estudiar SQL"])
    descripcion: str = Field(default="", max_length=1000)


class TareaActualizar(BaseModel):
    titulo: str | None = Field(default=None, min_length=1, max_length=120)
    descripcion: str | None = Field(default=None, max_length=1000)
    completada: bool | None = None


class Tarea(BaseModel):
    id: int
    titulo: str
    descripcion: str
    completada: bool
    creada: str
