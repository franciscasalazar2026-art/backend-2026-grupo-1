from datetime import date, time
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.domain.models import EstadoCita


class ServicioCitaCreate(BaseModel):
    servicio_id: int = Field(
        ..., gt=0, description="ID del servicio solicitado", examples=[1]
    )
    profesional_id: int = Field(
        ..., gt=0, description="ID del profesional asignado", examples=[1]
    )


class CitaCreate(BaseModel):
    cliente_id: int = Field(
        ..., gt=0, description="ID del cliente que reserva", examples=[1]
    )
    servicios: list[ServicioCitaCreate] = Field(
        default_factory=list,
        description="Lista de servicios y profesionales asignados a la cita",
    )
    servicio_id: int | None = Field(
        None,
        gt=0,
        description="ID del servicio (alternativa simple si no se envía la lista de servicios)",
        examples=[1],
    )
    profesional_id: int | None = Field(
        None,
        gt=0,
        description="ID del profesional (alternativa simple si no se envía la lista de servicios)",
        examples=[1],
    )
    fecha: date = Field(
        ..., description="Fecha de la cita (YYYY-MM-DD)", examples=["2026-12-01"]
    )
    hora: time = Field(
        ..., description="Hora de inicio (HH:MM:SS)", examples=["10:30:00"]
    )
    motivo: str = Field(
        ...,
        min_length=3,
        max_length=200,
        description="Motivo de la cita",
        examples=["Corte y peinado de temporada"],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "cliente_id": 1,
                "servicios": [{"servicio_id": 1, "profesional_id": 1}],
                "fecha": "2026-12-01",
                "hora": "10:30:00",
                "motivo": "Corte y peinado de temporada",
            }
        }
    )

    @model_validator(mode="after")
    def asegurar_servicios(self):
        if not self.servicios:
            if self.servicio_id is None or self.profesional_id is None:
                raise ValueError(
                    "Debes indicar al menos un servicio y su profesional."
                )
            self.servicios = [
                ServicioCitaCreate(
                    servicio_id=self.servicio_id,
                    profesional_id=self.profesional_id,
                )
            ]
        return self


class CitaUpdate(BaseModel):
    fecha: date | None = Field(
        None, description="Nueva fecha de la cita (YYYY-MM-DD)", examples=["2026-12-02"]
    )
    hora: time | None = Field(
        None, description="Nueva hora de inicio (HH:MM:SS)", examples=["11:00:00"]
    )
    motivo: str | None = Field(
        None,
        min_length=3,
        max_length=200,
        description="Nuevo motivo o nota de la cita",
        examples=["Confirmada por teléfono"],
    )
    estado: EstadoCita | None = Field(
        None, description="Nuevo estado de la cita", examples=["confirmada"]
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "estado": "confirmada",
                "motivo": "Confirmada por teléfono",
            }
        }
    )


class DetalleCitaResponse(BaseModel):
    servicio_id: int = Field(..., description="ID del servicio", examples=[1])
    servicio_nombre: str = Field(
        ..., description="Nombre del servicio", examples=["Corte de cabello"]
    )
    profesional_id: int = Field(
        ..., description="ID del profesional asignado", examples=[1]
    )
    profesional_nombre: str = Field(
        ..., description="Nombre del profesional asignado", examples=["Valentina Rojas"]
    )
    fecha_inicio: date = Field(
        ..., description="Fecha del servicio", examples=["2026-12-01"]
    )
    hora_inicio: time = Field(
        ..., description="Hora de inicio del servicio", examples=["10:30:00"]
    )
    duracion_minutos: int = Field(
        ..., description="Duración estimada en minutos", examples=[45]
    )
    precio: Decimal = Field(
        ..., description="Precio del servicio", examples=["15000.00"]
    )


class Cita(BaseModel):
    id: int = Field(..., description="Identificador único de la cita", examples=[1])
    cliente_id: int = Field(
        ..., description="ID del cliente asociado a la cita", examples=[1]
    )
    fecha: date = Field(
        ..., description="Fecha de la cita (YYYY-MM-DD)", examples=["2026-12-01"]
    )
    hora: time = Field(
        ..., description="Hora de inicio (HH:MM:SS)", examples=["10:30:00"]
    )
    motivo: str = Field(
        ...,
        description="Motivo de la cita",
        examples=["Corte y peinado de temporada"],
    )
    estado: EstadoCita = Field(
        ..., description="Estado actual de la cita", examples=["pendiente"]
    )
    servicio_id: int | None = Field(
        None, description="ID del servicio principal", examples=[1]
    )
    profesional_id: int | None = Field(
        None, description="ID del profesional principal", examples=[1]
    )
    servicios: list[DetalleCitaResponse] = Field(
        default_factory=list,
        description="Detalle de los servicios incluidos en la cita",
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "cliente_id": 1,
                "fecha": "2026-12-01",
                "hora": "10:30:00",
                "motivo": "Corte y peinado de temporada",
                "estado": "pendiente",
                "servicio_id": 1,
                "profesional_id": 1,
                "servicios": [
                    {
                        "servicio_id": 1,
                        "servicio_nombre": "Corte de cabello",
                        "profesional_id": 1,
                        "profesional_nombre": "Valentina Rojas",
                        "fecha_inicio": "2026-12-01",
                        "hora_inicio": "10:30:00",
                        "duracion_minutos": 45,
                        "precio": "15000.00",
                    }
                ],
            }
        },
    )
