from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base


class LimiteRecuperacionORM(Base):
    __tablename__ = "limites_recuperacion"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    tipo: Mapped[str] = mapped_column(String(10), nullable=False)

    identificador_hash: Mapped[str] = mapped_column(
        String(64), nullable=False
    )

    ventana_inicio: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    cantidad: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1
    )

    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "tipo IN ('correo', 'ip')",
            name="ck_limites_recuperacion_tipo",
        ),
        CheckConstraint(
            "cantidad > 0",
            name="ck_limites_recuperacion_cantidad",
        ),
        Index(
            "uq_limites_recuperacion_identificador",
            "tipo",
            "identificador_hash",
            unique=True,
        ),
    )