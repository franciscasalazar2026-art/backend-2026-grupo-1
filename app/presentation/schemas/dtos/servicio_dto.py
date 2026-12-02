from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ServicioBase(BaseModel):
    nombre: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Nombre del servicio (ej. Corte y Peinado)",
        examples=["Corte y Peinado"],
    )
    descripcion: str | None = Field(
        None,
        max_length=255,
        description="Descripción breve del servicio",
        examples=["Lavado, corte estilizado y secado"],
    )
    duracion_minutos: int = Field(
        ...,
        gt=0,
        description="Duración estimada en minutos",
        examples=[45],
    )
    precio: Decimal = Field(
        ...,
        ge=0,
        description="Precio del servicio en pesos",
        examples=["15000.00"],
    )


class ServicioCreate(ServicioBase):
    activo: bool = Field(
        True,
        description="Indica si el servicio estará disponible al crearse",
        examples=[True],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "nombre": "Corte y Peinado",
                "descripcion": "Lavado, corte estilizado y secado",
                "duracion_minutos": 45,
                "precio": "15000.00",
                "activo": True,
            }
        }
    )


class ServicioUpdate(BaseModel):
    nombre: str | None = Field(
        None,
        min_length=2,
        max_length=100,
        description="Nuevo nombre del servicio",
        examples=["Corte Premium"],
    )
    descripcion: str | None = Field(
        None,
        max_length=255,
        description="Nueva descripción breve del servicio",
        examples=["Lavado, corte, masaje capilar y secado"],
    )
    duracion_minutos: int | None = Field(
        None,
        gt=0,
        description="Nueva duración estimada en minutos",
        examples=[50],
    )
    precio: Decimal | None = Field(
        None,
        ge=0,
        description="Nuevo precio del servicio en pesos",
        examples=["18000.00"],
    )
    activo: bool | None = Field(
        None,
        description="Activa o desactiva el servicio",
        examples=[True],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "precio": "18000.00",
                "duracion_minutos": 50,
            }
        }
    )


class Servicio(ServicioBase):
    id: int = Field(..., description="Identificador único del servicio", examples=[1])
    activo: bool = Field(
        ...,
        description="Indica si el servicio está activo en el catálogo",
        examples=[True],
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "nombre": "Corte y Peinado",
                "descripcion": "Lavado, corte estilizado y secado",
                "duracion_minutos": 45,
                "precio": "15000.00",
                "activo": True,
            }
        },
    )
