
import pytest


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
    client, method, path
):
    response = client.request(method, path)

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
    client, auth_headers, method, path
):
    headers = auth_headers("cliente")

    response = client.request(
        method,
        path,
        headers=headers,
    )

    assert response.status_code == 403
