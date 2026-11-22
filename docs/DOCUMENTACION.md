# Documentación técnica — API de Tareas con FastAPI

## Objetivo
API REST de tareas con registro, login con JWT, contraseñas hasheadas y CRUD completo. Cada usuario ve solo sus tareas. Incluye documentación interactiva y tests.

## Estructura
```
app/main.py      # endpoints
app/modelos.py   # esquemas Pydantic
app/seguridad.py # hash + JWT
app/db.py        # acceso a SQLite
tests/test_api.py
```

## Conceptos aplicados
- API REST: métodos HTTP y códigos de estado (201, 204, 401, 404, 409, 422)
- Validación con Pydantic
- Inyección de dependencias de FastAPI
- Autenticación con JWT (OAuth2 Bearer)
- Hash de contraseñas con PBKDF2 + sal
- Consultas parametrizadas (evitan SQL injection)
- Tests de integración con TestClient

## Buenas prácticas aplicadas
- Código comentado en español explicando el *por qué*, no solo el *qué*.
- Funciones pequeñas con una sola responsabilidad.
- Pruebas automáticas que documentan el comportamiento esperado.
- Sin claves ni datos sensibles en el repositorio (`.gitignore`).
