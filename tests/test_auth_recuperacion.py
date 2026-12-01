"""Contrato HTTP de recuperación con servicio real y dependencias aisladas."""

from unittest.mock import create_autospec

import pytest

from app.application.services import auth_servicio
from app.application.services.auth_servicio import AuthServicio
from app.infrastructure.models.usuario import UsuarioORM
from app.infrastructure.repositories.limite_recuperacion_repository import (
    LimiteRecuperacionRepository,
)
from app.infrastructure.repositories.usuario_repository import UsuarioRepository
from app.infrastructure.security import decode_and_validate_token
from app.main import app
from app.presentation.dependencies import obtener_servicio_auth


@pytest.fixture
def recuperacion_aislada(monkeypatch):
    usuarios = create_autospec(UsuarioRepository, instance=True, spec_set=True)
    limites = create_autospec(
        LimiteRecuperacionRepository, instance=True, spec_set=True
    )
    limites.registrar_intento.return_value = True
    usuario = UsuarioORM(
        id=17,
        nombre="Cuenta de prueba",
        email="recuperacion@example.com",
        activo=True,
        token_version=2,
    )
    usuarios.obtener_por_email.return_value = usuario
    entrega = create_autospec(auth_servicio.deliver_recovery_token)
    monkeypatch.setattr(auth_servicio, "deliver_recovery_token", entrega)
    servicio = AuthServicio(usuarios, limites)
    app.dependency_overrides[obtener_servicio_auth] = lambda: servicio
    try:
        yield usuarios, limites, usuario, entrega
    finally:
        app.dependency_overrides.pop(obtener_servicio_auth, None)


@pytest.mark.parametrize(
    ("entorno", "devolver_token"),
    [
        (None, None),
        ("production", "true"),
        ("testing", "true"),
        ("development", "false"),
    ],
)
def test_recuperacion_conocida_desconocida_y_limitada_conserva_mismo_contrato(
    client, recuperacion_aislada, monkeypatch, entorno, devolver_token
):
    usuarios, limites, usuario, entrega = recuperacion_aislada
    for nombre, valor in [
        ("APP_ENV", entorno),
        ("RECOVERY_TOKEN_RETURN_IN_RESPONSE", devolver_token),
    ]:
        if valor is None:
            monkeypatch.delenv(nombre, raising=False)
        else:
            monkeypatch.setenv(nombre, valor)

    conocida = client.post("/auth/forgot-password", json={"email": usuario.email})
    entrega.assert_called_once()
    usuarios.obtener_por_email.return_value = None
    desconocida = client.post(
        "/auth/forgot-password", json={"email": "desconocida@example.com"}
    )
    consultas_anteriores = usuarios.obtener_por_email.call_count
    limites.registrar_intento.return_value = False
    limitada = client.post("/auth/forgot-password", json={"email": usuario.email})

    assert (
        conocida.status_code == desconocida.status_code == limitada.status_code == 200
    )
    assert conocida.json() == desconocida.json() == limitada.json()
    assert set(conocida.json()) == {"mensaje"}
    assert isinstance(conocida.json()["mensaje"], str)
    assert "contraseña" in conocida.json()["mensaje"]
    assert usuarios.obtener_por_email.call_count == consultas_anteriores
    entrega.assert_called_once()


def test_token_por_json_requiere_desarrollo_y_flag_explicito(
    client, recuperacion_aislada, monkeypatch
):
    _, _, usuario, entrega = recuperacion_aislada
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("RECOVERY_TOKEN_RETURN_IN_RESPONSE", "true")

    respuesta = client.post("/auth/forgot-password", json={"email": usuario.email})

    assert respuesta.status_code == 200
    assert set(respuesta.json()) == {"mensaje", "debug_token"}
    assert respuesta.json()["debug_token"] == entrega.call_args.args[1]
    payload = decode_and_validate_token(
        respuesta.json()["debug_token"], expected_type="recovery"
    )
    assert payload["sub"] == str(usuario.id)
    assert payload["ver"] == usuario.token_version


def test_logout_no_agrega_campos_de_recuperacion(client, monkeypatch):
    servicio = create_autospec(AuthServicio, instance=True, spec_set=True)
    monkeypatch.setitem(
        app.dependency_overrides, obtener_servicio_auth, lambda: servicio
    )

    respuesta = client.post(
        "/auth/logout", json={"refresh_token": "refresh-de-prueba-aislada"}
    )

    assert respuesta.status_code == 200
    assert set(respuesta.json()) == {"mensaje"}
    servicio.cerrar_sesion.assert_called_once_with(
        raw_refresh_token="refresh-de-prueba-aislada"
    )
