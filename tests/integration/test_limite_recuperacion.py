
import pytest
from sqlalchemy.orm import Session

from app.infrastructure.repositories.limite_recuperacion_repository import (
    LimiteRecuperacionRepository,
)


def test_permite_solicitudes_hasta_el_limite(postgres_engine):
    with Session(postgres_engine) as db:
        repo = LimiteRecuperacionRepository(db)

        for _ in range(3):
            resultado = repo.registrar_intento(
                tipo="correo",
                identificador_hash="hash_correo",
                limite=3,
            )
            assert resultado is True


def test_bloquea_solicitudes_que_superan_el_limite(postgres_engine):
    with Session(postgres_engine) as db:
        repo = LimiteRecuperacionRepository(db)

        for _ in range(3):
            repo.registrar_intento(
                tipo="correo",
                identificador_hash="hash_correo",
                limite=3,
            )

        resultado = repo.registrar_intento(
            tipo="correo",
            identificador_hash="hash_correo",
            limite=3,
        )

        assert resultado is False


def test_identificadores_distintos_tienen_contadores_independientes(
    postgres_engine,
):
    with Session(postgres_engine) as db:
        repo = LimiteRecuperacionRepository(db)

        assert repo.registrar_intento(
            "correo", "hash_uno", 1
        ) is True

        assert repo.registrar_intento(
            "correo", "hash_dos", 1
        ) is True


def test_correo_e_ip_tienen_contadores_independientes(postgres_engine):
    with Session(postgres_engine) as db:
        repo = LimiteRecuperacionRepository(db)

        assert repo.registrar_intento(
            "correo", "hash_compartido", 1
        ) is True

        assert repo.registrar_intento(
            "ip", "hash_compartido", 1
        ) is True


def test_rechaza_tipo_de_identificador_invalido(postgres_engine):
    with Session(postgres_engine) as db:
        repo = LimiteRecuperacionRepository(db)

        with pytest.raises(ValueError):
            repo.registrar_intento(
                "usuario", "hash_invalido", 3
            )


@pytest.mark.parametrize(
    ("limite", "ventana"),
    [(0, 15), (-1, 15), (3, 0), (3, -1)],
)
def test_rechaza_limites_y_ventanas_invalidas(
    postgres_engine, limite, ventana
):
    with Session(postgres_engine) as db:
        repo = LimiteRecuperacionRepository(db)

        with pytest.raises(ValueError):
            repo.registrar_intento(
                "correo",
                "hash_invalido",
                limite=limite,
                ventana_minutos=ventana,
            )
