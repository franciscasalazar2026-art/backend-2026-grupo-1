from datetime import datetime, timedelta

import pytest

from app.domain.rules.reglas_fecha import validar_fecha_futura


def test_fecha_futura_es_valida():
    ahora = datetime(2026, 12, 1, 10, 0)
    fecha = ahora + timedelta(days=1)

    assert validar_fecha_futura(fecha, ahora) is None


def test_fecha_pasada_no_es_valida():
    ahora = datetime(2026, 12, 1, 10, 0)
    fecha = ahora - timedelta(days=1)

    with pytest.raises(ValueError, match="pasado"):
        validar_fecha_futura(fecha, ahora)


def test_fecha_igual_a_ahora_no_es_valida():
    ahora = datetime(2026, 12, 1, 10, 0)

    with pytest.raises(ValueError):
        validar_fecha_futura(ahora, ahora)
