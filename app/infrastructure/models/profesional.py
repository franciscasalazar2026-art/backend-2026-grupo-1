from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database import Base

if TYPE_CHECKING:
    from app.infrastructure.models.profesional_servicio import ProfesionalServicioORM


class ProfesionalORM(Base):
    __tablename__ = "profesionales"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    nombre: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    especialidad: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(254), nullable=False, unique=True, index=True
    )

    telefono: Mapped[str] = mapped_column(
        String(15), nullable=False
    )

    activo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    profesional_servicios: Mapped[list["ProfesionalServicioORM"]] = relationship(
        "ProfesionalServicioORM",
        back_populates="profesional",
    )
