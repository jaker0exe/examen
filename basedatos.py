import os
import pymysql
from pymysql.cursors import DictCursor
from dotenv import load_dotenv
from fastapi import HTTPException, status

load_dotenv()


def obtener_bd():
    try:
        return pymysql.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", 3306)),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "matrices"),
            cursorclass=DictCursor,
            autocommit=True,
        )
    except pymysql.MySQLError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Error de base de datos: {error}",
        )