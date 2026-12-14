import os
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv

load_dotenv()

CLAVE_SECRETA = os.getenv("JWT_SECRET", "clave_secreta_2026")
ALGORITMO = "HS256"
esquema_portador = HTTPBearer()


def crear_token(datos: dict) -> str:
    carga = datos.copy()
    carga["exp"] = datetime.now(timezone.utc) + timedelta(hours=2)
    return jwt.encode(carga, CLAVE_SECRETA, algorithm=ALGORITMO)


def usuario_actual(credenciales: HTTPAuthorizationCredentials = Depends(esquema_portador)) -> dict:
    try:
        carga = jwt.decode(credenciales.credentials, CLAVE_SECRETA, algorithms=[ALGORITMO])
        if "id" not in carga or "nombre" not in carga:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido.")
        return {"id": carga["id"], "nombre": carga["nombre"]}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expirado.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido.")