import pytest


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", "/profesionales"),
        ("PUT", "/profesionales/1"),
        ("DELETE", "/profesionales/1"),
        ("PATCH", "/profesionales/1/restaurar"),
        ("POST", "/profesionales/1/servicios"),
    ],
)
def test_operaciones_administrativas_requieren_autenticacion(
    client, method, path
):
    response = client.request(
        method,
        path,
        json={
            "nombre": "Profesional de prueba",
            "especialidad": "Manicure",
            "email": "prueba@example.com",
            "telefono": "912345678",
            "activo": True,
            "servicio_id": 1,
        },
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", "/profesionales"),
        ("PUT", "/profesionales/1"),
        ("DELETE", "/profesionales/1"),
        ("PATCH", "/profesionales/1/restaurar"),
        ("POST", "/profesionales/1/servicios"),
    ],
)
def test_usuario_cliente_no_puede_administrar_profesionales(
    client, auth_headers, method, path
):
    headers = auth_headers("cliente")

    response = client.request(
        method,
        path,
        headers=headers,
        json={
            "nombre": "Profesional de prueba",
            "especialidad": "Manicure",
            "email": "prueba@example.com",
            "telefono": "912345678",
            "activo": True,
            "servicio_id": 1,
        },
    )

    assert response.status_code == 403
