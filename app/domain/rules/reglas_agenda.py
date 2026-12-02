from datetime import datetime


def existe_solapamiento(
    inicio: datetime,
    fin: datetime,
    inicio_existente: datetime,
    fin_existente: datetime,
) -> bool:
    if inicio_existente.tzinfo is None and inicio.tzinfo is not None:
        inicio_existente = inicio_existente.replace(tzinfo=inicio.tzinfo)
        fin_existente = fin_existente.replace(tzinfo=inicio.tzinfo)

    elif inicio_existente.tzinfo is not None and inicio.tzinfo is None:
        inicio = inicio.replace(tzinfo=inicio_existente.tzinfo)
        fin = fin.replace(tzinfo=inicio_existente.tzinfo)

    return inicio < fin_existente and inicio_existente < fin
