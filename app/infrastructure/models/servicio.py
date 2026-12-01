from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database import Base

if TYPE_CHECKING:
    from app.infrastructure.models.profesional_servicio import ProfesionalServicioORM


class ServicioORM(Base):
    __tablename__ = "servicios"

    __table_args__ = (
        CheckConstraint(
            "duracion_minutos > 0",
            name="ck_servicios_duracion_positiva",
        ),
        CheckConstraint(
            "precio >= 0",
            name="ck_servicios_precio_no_negativo",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    nombre: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    descripcion: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    duracion_minutos: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    precio: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    activo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    profesional_servicios: Mapped[list["ProfesionalServicioORM"]] = relationship(
        "ProfesionalServicioORM",
        back_populates="servicio",
    )
