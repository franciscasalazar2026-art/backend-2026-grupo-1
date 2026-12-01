from datetime import UTC, datetime, timedelta

from sqlalchemy import case
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.infrastructure.models.limite_recuperacion import (
    LimiteRecuperacionORM,
)


class LimiteRecuperacionRepository:
    def __init__(self, db: Session):
        self.db = db

    def registrar_intento(
        self,
        tipo: str,
        identificador_hash: str,
        limite: int,
        ventana_minutos: int = 15,
    ) -> bool:
        if tipo not in {"correo", "ip"}:
            raise ValueError("Tipo de identificador inválido.")

        if limite < 1 or ventana_minutos < 1:
            raise ValueError("El límite y la ventana deben ser positivos.")

        ahora = datetime.now(UTC)
        inicio = ahora - timedelta(minutes=ventana_minutos)
        tabla = LimiteRecuperacionORM.__table__

        sentencia = insert(tabla).values(
            tipo=tipo,
            identificador_hash=identificador_hash,
            ventana_inicio=ahora,
            cantidad=1,
            actualizado_en=ahora,
        )

        sentencia = sentencia.on_conflict_do_update(
            index_elements=["tipo", "identificador_hash"],
            set_={
                "cantidad": case(
                    (tabla.c.ventana_inicio <= inicio, 1),
                    else_=tabla.c.cantidad + 1,
                ),
                "ventana_inicio": case(
                    (tabla.c.ventana_inicio <= inicio, ahora),
                    else_=tabla.c.ventana_inicio,
                ),
                "actualizado_en": ahora,
            },
        ).returning(tabla.c.cantidad)

        try:
            cantidad = self.db.execute(sentencia).scalar_one()
            self.db.commit()
            return cantidad <= limite
        except Exception:
            self.db.rollback()
            raise
