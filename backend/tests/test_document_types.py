def test_create_document_type(client):
    response = client.post("/api/v1/document-types", json={
        "code": "test_type",
        "name": "Tipo de test",
        "description": "Para pruebas",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["code"] == "test_type"
    assert data["name"] == "Tipo de test"
    assert data["is_active"] is True


def test_list_document_types(client):
    # Crear un tipo primero
    client.post("/api/v1/document-types", json={
        "code": "test_list",
        "name": "Test list",
    })
    response = client.get("/api/v1/document-types")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


def test_duplicate_code_fails(client):
    client.post("/api/v1/document-types", json={"code": "dup", "name": "Dup 1"})
    response = client.post("/api/v1/document-types", json={"code": "dup", "name": "Dup 2"})
    assert response.status_code == 400


def test_update_document_type(client):
    create_resp = client.post("/api/v1/document-types", json={"code": "upd", "name": "Original"})
    dt_id = create_resp.json()["id"]

    response = client.put(f"/api/v1/document-types/{dt_id}", json={"name": "Actualizado"})
    assert response.status_code == 200
    assert response.json()["name"] == "Actualizado"


def test_delete_document_type(client):
    create_resp = client.post("/api/v1/document-types", json={"code": "del", "name": "Delete me"})
    dt_id = create_resp.json()["id"]

    response = client.delete(f"/api/v1/document-types/{dt_id}")
    assert response.status_code == 204

    get_resp = client.get(f"/api/v1/document-types/{dt_id}")
    assert get_resp.status_code == 404
