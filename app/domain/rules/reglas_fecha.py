from datetime import datetime


def validar_fecha_futura(
    fecha: datetime,
    ahora: datetime | None = None,
) -> None:
    if ahora is None:
        ahora = (
            datetime.now(fecha.tzinfo)
            if fecha.tzinfo is not None
            else datetime.now()
        )

    if fecha <= ahora:
        raise ValueError("No se puede agendar una cita en el pasado.")