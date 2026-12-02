from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import app
from app.presentation.exception_handlers import registrar_manejadores_errores

client = TestClient(app)


def test_openapi_and_health_report_the_same_api_version():
    health = client.get("/")
    contract = client.get("/openapi.json")

    assert health.status_code == contract.status_code == 200
    assert health.json()["version"] == contract.json()["info"]["version"]


def test_unhandled_exception_returns_500_with_error_id():
    test_app = FastAPI()
    registrar_manejadores_errores(test_app)

    @test_app.get("/boom")
    def boom():
        raise RuntimeError("fallo interno sensible")

    test_client = TestClient(test_app, raise_server_exceptions=False)
    response = test_client.get("/boom")

    assert response.status_code == 500
    body = response.json()
    assert body["error"] == "INTERNAL_SERVER_ERROR"
    assert "error_id" in body and len(body["error_id"]) == 8
    assert "fallo interno sensible" not in response.text
