from pydantic import BaseModel, ConfigDict, Field

from app.presentation.schemas.dtos.cliente_dto import EmailFlexible


class ProfesionalBase(BaseModel):
    nombre: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Nombre del profesional",
        examples=["Valeria Muñoz"],
    )
    especialidad: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Especialidad principal",
        examples=["Estilista"],
    )
    email: EmailFlexible = Field(
        ...,
        description="Correo electrónico del profesional",
        examples=["valeria.munoz@ejemplo.test"],
    )
    telefono: str = Field(
        ...,
        min_length=8,
        max_length=15,
        description="Teléfono de contacto",
        examples=["+56911223344"],
    )


class ProfesionalCreate(ProfesionalBase):
    activo: bool = Field(
        True,
        description="Indica si el profesional estará activo al crearse",
        examples=[True],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "nombre": "Valeria Muñoz",
                "especialidad": "Estilista",
                "email": "valeria.munoz@ejemplo.test",
                "telefono": "+56911223344",
                "activo": True,
            }
        }
    )


class ProfesionalUpdate(BaseModel):
    nombre: str | None = Field(
        None,
        min_length=2,
        max_length=100,
        description="Nuevo nombre del profesional",
        examples=["Valeria Muñoz Soto"],
    )
    especialidad: str | None = Field(
        None,
        min_length=2,
        max_length=100,
        description="Nueva especialidad principal",
        examples=["Colorimetría"],
    )
    email: EmailFlexible | None = Field(
        None,
        description="Nuevo correo electrónico del profesional",
        examples=["valeria.nueva@ejemplo.test"],
    )
    telefono: str | None = Field(
        None,
        min_length=8,
        max_length=15,
        description="Nuevo teléfono de contacto",
        examples=["+56999887766"],
    )
    activo: bool | None = Field(
        None,
        description="Activa o desactiva al profesional",
        examples=[True],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "especialidad": "Colorimetría",
                "telefono": "+56999887766",
            }
        }
    )


class Profesional(ProfesionalBase):
    id: int = Field(
        ..., description="Identificador único del profesional", examples=[1]
    )
    activo: bool = Field(
        ...,
        description="Indica si el profesional está activo en el sistema",
        examples=[True],
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "nombre": "Valeria Muñoz",
                "especialidad": "Estilista",
                "email": "valeria.munoz@ejemplo.test",
                "telefono": "+56911223344",
                "activo": True,
            }
        },
    )
