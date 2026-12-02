def test_list_clientes_sin_resultados_retorna_pagina_vacia(admin_client):
    response = admin_client.get("/clientes?limit=10&offset=0")
    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0
    assert body["limite"] == 10


def test_list_clientes_offset_fuera_de_rango_retorna_lista_vacia(admin_client):
    created = admin_client.post("/clientes", json=cliente_payload())
    assert created.status_code == 201

    response = admin_client.get("/clientes?limit=10&offset=50")
    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 1
