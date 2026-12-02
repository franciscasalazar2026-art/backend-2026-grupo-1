from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class RespuestaPaginada(BaseModel, Generic[T]):
    items: list[T] = Field(
        ..., description="Lista de elementos de la página actual"
    )
    total: int = Field(
        ..., ge=0, description="Cantidad total de registros encontrados", examples=[25]
    )
    pagina: int = Field(
        ..., ge=1, description="Número de página actual", examples=[1]
    )
    limite: int = Field(
        ..., ge=1, description="Cantidad máxima de elementos por página", examples=[10]
    )
    total_paginas: int = Field(
        ..., ge=0, description="Cantidad total de páginas disponibles", examples=[3]
    )
