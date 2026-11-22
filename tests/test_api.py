"""
Tests de la API con pytest + TestClient.
Ejecutar desde la raíz del repo:   pytest -v
"""
import pytest
from fastapi.testclient import TestClient

from app import db as repo
from app.main import app, obtener_db


@pytest.fixture
def cliente():
    # Cada test usa una base nueva en memoria: los tests no se pisan entre sí
    conexion = repo.conectar(":memory:")
    app.dependency_overrides[obtener_db] = lambda: conexion
    yield TestClient(app)
    app.dependency_overrides.clear()


def registrar_y_loguear(cliente, email="ana@correo.com", password="claveSegura1"):
    cliente.post("/auth/registro", json={"email": email, "password": password})
    r = cliente.post("/auth/login", data={"username": email, "password": password})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_inicio(cliente):
    assert cliente.get("/").status_code == 200


def test_registro_duplicado(cliente):
    datos = {"email": "ana@correo.com", "password": "claveSegura1"}
    assert cliente.post("/auth/registro", json=datos).status_code == 201
    assert cliente.post("/auth/registro", json=datos).status_code == 409


def test_password_corta_da_422(cliente):
    r = cliente.post("/auth/registro", json={"email": "a@b.com", "password": "123"})
    assert r.status_code == 422


def test_login_incorrecto(cliente):
    registrar_y_loguear(cliente)
    r = cliente.post("/auth/login", data={"username": "ana@correo.com", "password": "otra"})
    assert r.status_code == 401


def test_sin_token_da_401(cliente):
    assert cliente.get("/tareas").status_code == 401


def test_crud_completo(cliente):
    h = registrar_y_loguear(cliente)

    r = cliente.post("/tareas", json={"titulo": "Estudiar SQL"}, headers=h)
    assert r.status_code == 201
    tarea = r.json()
    assert tarea["completada"] is False

    r = cliente.patch(f"/tareas/{tarea['id']}", json={"completada": True}, headers=h)
    assert r.json()["completada"] is True

    assert len(cliente.get("/tareas?completada=true", headers=h).json()) == 1
    assert len(cliente.get("/tareas?completada=false", headers=h).json()) == 0

    assert cliente.delete(f"/tareas/{tarea['id']}", headers=h).status_code == 204
    assert cliente.get(f"/tareas/{tarea['id']}", headers=h).status_code == 404


def test_un_usuario_no_ve_tareas_de_otro(cliente):
    h_ana = registrar_y_loguear(cliente, "ana@correo.com")
    h_luis = registrar_y_loguear(cliente, "luis@correo.com")
    tarea = cliente.post("/tareas", json={"titulo": "Privada"}, headers=h_ana).json()
    assert cliente.get(f"/tareas/{tarea['id']}", headers=h_luis).status_code == 404
    assert cliente.get("/tareas", headers=h_luis).json() == []
