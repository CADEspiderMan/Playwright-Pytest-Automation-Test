def test_patch_note_success(client):
    create_response = client.post(
        "/notes",
        json={"title": "Before Update"},
    )

    assert create_response.status_code == 201

    note_id = create_response.json()["id"]

    response = client.patch(
        f"/notes/{note_id}",
        json={"title": "After Update"},
    )

    assert response.status_code == 200

    data = response.json()
    assert data["title"] == "After Update"
    assert data["id"] == note_id

    response = client.get(
        "/notes",
        params = {"title" : "After Update"}
    )

    data = response.json()

    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["id"] == note_id
    assert data["items"][0]["title"] == "After Update"

def test_patch_note_not_found(client):
    response = client.patch(
        "/notes/999999",
        json = {"title" : "New Title"}
    )

    assert response.status_code == 404


def test_path_blank_title(client):
    created = client.post(
        "/notes",
        json={"title": "Original"},
    )

    assert created.status_code == 201
    note_id = created.json()["id"]

    response = client.patch(
        f"/notes/{note_id}",
        json={"title": "   "},
    )

    assert response.status_code == 422

def test_path_duplicate_title(client):
    response1 = client.post(
        "/notes",
        json = {"title" : "Python"}
    )

    assert response1.status_code == 201

    python_id = response1.json()["id"]

    response2 = client.post(
        "/notes",
        json ={"title" : "FastAPI"}
    )

    assert response2.status_code == 201

    response = client.patch(
        f"/notes/{python_id}",
        json={"title": "FastAPI"}
    
    )

    assert response.status_code == 409

def test_patch_missing_title(client):
    created = client.post(
        "/notes",
        json={"title": "Original"},
    )

    assert created.status_code == 201

    note_id = created.json()["id"]

    response = client.patch(
        f"/notes/{note_id}",
        json={},
    )

    assert response.status_code == 422

def test_delete_note_success(client):
    created = client.post(
        "/notes",
        json = {"title" : "Delete Me"}
    )

    assert created.status_code == 201
    note_id = created.json()["id"]

    response = client.delete(
        f"/notes/{note_id}"
    )

    assert response.status_code == 204
    assert response.content == b""

    response = client.get(
        "/notes",
        params = {"title" : "Delete Me"}
    
    )   

    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0

def test_delete_note_not_found(client):
    response = client.delete(
        "/notes/0"
    )

    assert response.status_code == 404