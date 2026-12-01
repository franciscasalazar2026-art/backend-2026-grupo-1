from datetime import date, timedelta

import pytest


def obtener_payload(agenda_ids):
    fecha = date.today() + timedelta(days=3)

    return {
        "cliente_id": agenda_ids["cliente_id"],
        "servicio_id": agenda_ids["servicio_id"],
        "profesional_id": agenda_ids["profesional_id"],
        "fecha": fecha.isoformat(),
        "hora": "10:00:00",
        "motivo": "Prueba de seguridad",
    }


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/citas"),
        ("POST", "/citas"),
        ("GET", "/citas/1"),
        ("PUT", "/citas/1"),
        ("DELETE", "/citas/1"),
    ],
)
def test_endpoints_citas_requieren_autenticacion(
    client, agenda_ids, method, path
):
    response = client.request(
        method,
        path,
        json=obtener_payload(agenda_ids)
        if method in ("POST", "PUT")
        else None,
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/citas"),
        ("POST", "/citas"),
        ("GET", "/citas/1"),
        ("PUT", "/citas/1"),
        ("DELETE", "/citas/1"),
    ],
)
def test_usuario_cliente_no_puede_administrar_citas(
    client, auth_headers, agenda_ids, method, path
):
    headers = auth_headers("cliente")

    response = client.request(
        method,
        path,
        headers=headers,
        json=obtener_payload(agenda_ids)
        if method in ("POST", "PUT")
        else None,
    )

    assert response.status_code == 403
