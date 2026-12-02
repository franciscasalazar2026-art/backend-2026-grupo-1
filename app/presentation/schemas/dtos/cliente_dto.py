import re
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

_EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validar_email_flexible(value: str) -> str:
    limpio = value.strip().lower()
    if not _EMAIL_REGEX.match(limpio):
        raise ValueError(
            "El correo electrónico debe tener un formato válido (ej. usuario@dominio.cl)."
        )
    return limpio


EmailFlexible = Annotated[str, AfterValidator(_validar_email_flexible)]


class ClienteBase(BaseModel):
    nombre: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Nombre completo del cliente",
        examples=["Camila Soto"],
    )
    email: EmailFlexible = Field(
        ...,
        description="Correo electrónico del cliente (acepta dominios de prueba .test)",
        examples=["camila.soto@ejemplo.test"],
    )
    telefono: str = Field(
        ...,
        min_length=8,
        max_length=15,
        description="Teléfono de contacto",
        examples=["+56912345678"],
    )


class ClienteCreate(ClienteBase):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "nombre": "Camila Soto",
                "email": "camila.soto@ejemplo.test",
                "telefono": "+56912345678",
            }
        }
    )


class ClienteUpdate(BaseModel):
    nombre: str | None = Field(
        None,
        min_length=2,
        max_length=100,
        description="Nuevo nombre completo del cliente",
        examples=["Camila Soto Pérez"],
    )
    email: EmailFlexible | None = Field(
        None,
        description="Nuevo correo electrónico del cliente",
        examples=["camila.nueva@ejemplo.test"],
    )
    telefono: str | None = Field(
        None,
        min_length=8,
        max_length=15,
        description="Nuevo teléfono de contacto",
        examples=["+56987654321"],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "telefono": "+56987654321",
            }
        }
    )


class Cliente(ClienteBase):
    id: int = Field(..., description="Identificador único del cliente", examples=[1])
    activo: bool = Field(
        ...,
        description="Indica si el cliente está activo en el sistema",
        examples=[True],
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "nombre": "Camila Soto",
                "email": "camila.soto@ejemplo.test",
                "telefono": "+56912345678",
                "activo": True,
            }
        },
    )
