# API de Tareas con FastAPI

![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white&style=for-the-badge) ![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white&style=for-the-badge) ![JWT](https://img.shields.io/badge/JWT-000000?logo=jsonwebtokens&logoColor=white&style=for-the-badge)

API REST de tareas con registro, login con JWT, contraseñas hasheadas y CRUD completo. Cada usuario ve solo sus tareas. Incluye documentación interactiva y tests.

## 🛠️ Tecnologías

- Python 3.10+
- FastAPI
- Pydantic
- SQLite
- PyJWT
- pytest

## ▶️ Cómo ejecutarlo

```bash
# 1. Crear y activar un entorno virtual (Windows)
python -m venv .venv
.venv\Scripts\activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Levantar el servidor
uvicorn app.main:app --reload
```

Abrí http://127.0.0.1:8000/docs para probar la API desde el navegador: registrate, tocá **Authorize** e iniciá sesión.

```bash
# Pruebas
pytest -v
```

## 🧠 Lo que practiqué

- API REST: métodos HTTP y códigos de estado (201, 204, 401, 404, 409, 422)
- Validación con Pydantic
- Inyección de dependencias de FastAPI
- Autenticación con JWT (OAuth2 Bearer)
- Hash de contraseñas con PBKDF2 + sal
- Consultas parametrizadas (evitan SQL injection)
- Tests de integración con TestClient

## 📁 Estructura

```
app/main.py      # endpoints
app/modelos.py   # esquemas Pydantic
app/seguridad.py # hash + JWT
app/db.py        # acceso a SQLite
tests/test_api.py
docs/                   # documentación
images/                 # capturas
version_history/        # historial de cambios
```

## 🚀 Próximas mejoras

- [ ] Migrar a PostgreSQL con SQLAlchemy
- [ ] Desplegar en Render
- [ ] Conectar el frontend de tasky-kanban

## 👩‍💻 Autora

**Estela Oviedo Cortez** — Desarrolladora Full Stack en formación.
[LinkedIn](https://www.linkedin.com/in/estela-oviedo-cortez-796303228) · [GitHub](https://github.com/estela-oviedo-data)

## 📄 Licencia

MIT. Ver [LICENSE](LICENSE).
