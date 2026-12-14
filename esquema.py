from typing import List, Union
from pydantic import BaseModel, model_validator

Numero = Union[int, float]
Matriz = List[List[Numero]]


class DatosLogin(BaseModel):
    nombre: str
    contrasena: str


class TokenSalida(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UsuarioSalida(BaseModel):
    id: int
    nombre: str


class MatricesEntrada(BaseModel):
    matriz_a: Matriz
    matriz_b: Matriz

    @model_validator(mode="after")
    def validar_matrices(self) -> "MatricesEntrada":
        for nombre_matriz, m in [("matriz_a", self.matriz_a), ("matriz_b", self.matriz_b)]:
            if not m or not m[0]:
                raise ValueError(f"{nombre_matriz} no puede estar vacía.")
            cols = len(m[0])
            if any(len(fila) != cols for fila in m):
                raise ValueError(f"{nombre_matriz} tiene filas de distinta longitud.")

        if len(self.matriz_a[0]) != len(self.matriz_b):
            raise ValueError("Matrices incompatibles: columnas de A != filas de B.")
        return self


class MatricesSalida(BaseModel):
    resultado: Matriz