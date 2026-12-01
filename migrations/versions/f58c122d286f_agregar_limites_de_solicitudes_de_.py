"""Agregar limites de solicitudes de recuperacion.

Revision ID: f58c122d286f
Revises: c4d987ee6f20
"""

import sqlalchemy as sa
from alembic import op

revision = "f58c122d286f"
down_revision = "c4d987ee6f20"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "limites_recuperacion",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tipo", sa.String(length=10), nullable=False),
        sa.Column("identificador_hash", sa.String(length=64), nullable=False),
        sa.Column("ventana_inicio", sa.DateTime(timezone=True), nullable=False),
        sa.Column("cantidad", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "tipo IN ('correo', 'ip')",
            name="ck_limites_recuperacion_tipo",
        ),
        sa.CheckConstraint(
            "cantidad > 0",
            name="ck_limites_recuperacion_cantidad",
        ),
    )

    op.create_index(
        "uq_limites_recuperacion_identificador",
        "limites_recuperacion",
        ["tipo", "identificador_hash"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(
        "uq_limites_recuperacion_identificador",
        table_name="limites_recuperacion",
    )
    op.drop_table("limites_recuperacion")