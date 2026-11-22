"""
Seguridad: hash de contraseñas y tokens JWT.

- Las contraseñas NUNCA se guardan en texto plano. Usamos PBKDF2 (biblioteca estándar)
  con una "sal" aleatoria distinta para cada usuario.
- Al iniciar sesión entregamos un JWT firmado que vence en 60 minutos.
"""
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt  # paquete PyJWT

# En producción la clave se lee de una variable de entorno, nunca se escribe en el código
CLAVE_SECRETA = os.getenv("JWT_SECRET", "cambiar-esta-clave-en-produccion")
ALGORITMO = "HS256"
MINUTOS_VALIDEZ = 60
ITERACIONES = 200_000


def hashear_password(password: str) -> str:
    sal = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), sal.encode(), ITERACIONES).hex()
    return f"{sal}${digest}"


def verificar_password(password: str, guardado: str) -> bool:
    sal, digest = guardado.split("$")
    calculado = hashlib.pbkdf2_hmac("sha256", password.encode(), sal.encode(), ITERACIONES).hex()
    return hmac.compare_digest(calculado, digest)  # comparación en tiempo constante


def crear_token(email: str) -> str:
    ahora = datetime.now(timezone.utc)
    datos = {"sub": email, "iat": ahora, "exp": ahora + timedelta(minutes=MINUTOS_VALIDEZ)}
    return jwt.encode(datos, CLAVE_SECRETA, algorithm=ALGORITMO)


def leer_token(token: str) -> str | None:
    """Devuelve el email si el token es válido y no venció; si no, None."""
    try:
        return jwt.decode(token, CLAVE_SECRETA, algorithms=[ALGORITMO])["sub"]
    except jwt.PyJWTError:
        return None
