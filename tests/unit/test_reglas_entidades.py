import pytest

from app.domain.rules.reglas_entidades import (
    validar_cliente_activo,
    validar_profesional_activo,
    validar_servicio_activo,
)


@pytest.mark.parametrize(
    "validar",
    [
        validar_cliente_activo,
        validar_profesional_activo,
        validar_servicio_activo,
    ],
)
def test_entidad_activa_es_valida(validar):
    assert validar(True) is None


@pytest.mark.parametrize(
    ("validar", "mensaje"),
    [
        (validar_cliente_activo, "cliente"),
        (validar_profesional_activo, "profesional"),
        (validar_servicio_activo, "servicio"),
    ],
)
def test_entidad_inactiva_no_es_valida(validar, mensaje):
    with pytest.raises(ValueError, match=mensaje):
        validar(False)
