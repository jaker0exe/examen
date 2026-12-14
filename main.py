import hashlib
from fastapi import FastAPI, Depends, HTTPException, status
from basedatos import obtener_bd
from esquema import (
    DatosLogin,
    TokenSalida,
    UsuarioSalida,
    MatricesEntrada,
    MatricesSalida,
)
from seguridad import crear_token, usuario_actual

app = FastAPI(title="API Multiplicación de Matrices")


def verificar_clave(clave_ingresada: str, clave_bd: str) -> bool:
    sha256 = hashlib.sha256(clave_ingresada.encode()).hexdigest()
    return clave_ingresada == clave_bd or sha256 == clave_bd


def multiplicar(a: list, b: list) -> list:
    filas_a, cols_a, cols_b = len(a), len(a[0]), len(b[0])
    return [
        [sum(a[i][k] * b[k][j] for k in range(cols_a)) for j in range(cols_b)]
        for i in range(filas_a)
    ]


@app.post("/login/", response_model=TokenSalida)
def iniciar_sesion(datos: DatosLogin):
    conexion = obtener_bd()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id, nombre, contrasena FROM usuarios WHERE nombre = %s",
                (datos.nombre,),
            )
            usuario = cursor.fetchone()
    finally:
        conexion.close()

    if not usuario or not verificar_clave(datos.contrasena, usuario["contrasena"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas.",
        )

    return TokenSalida(access_token=crear_token({"id": usuario["id"], "nombre": usuario["nombre"]}))


@app.post("/multiplica", response_model=MatricesSalida)
def multiplica(datos: MatricesEntrada, _: dict = Depends(usuario_actual)):
    return MatricesSalida(resultado=multiplicar(datos.matriz_a, datos.matriz_b))


@app.get("/credenciales", response_model=UsuarioSalida)
def credenciales(usuario: dict = Depends(usuario_actual)):
    conexion = obtener_bd()
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT id, nombre FROM usuarios WHERE id = %s", (usuario["id"],))
            fila = cursor.fetchone()
    finally:
        conexion.close()

    if not fila:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado.")
    return UsuarioSalida(id=fila["id"], nombre=fila["nombre"])