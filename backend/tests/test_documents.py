import io


def test_list_documents_empty(client):
    response = client.get("/api/v1/documents")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["items"] == []


def test_upload_invalid_extension(client):
    file_content = b"test content"
    response = client.post(
        "/api/v1/documents",
        files={"file": ("test.txt", io.BytesIO(file_content), "text/plain")},
    )
    assert response.status_code == 400


def test_document_not_found(client):
    response = client.get("/api/v1/documents/nonexistent-id")
    assert response.status_code == 404
