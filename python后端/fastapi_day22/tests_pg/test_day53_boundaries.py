import pytest

@pytest.mark.parametrize(
        "params",
        [
            {"limit": 0},
            {"limit": -1},
            {"limit": 101},
            {"skip": -1},
            {"skip": "abc"},
        ],
)

def test_invalid_pagination_params(client , params):

    response = client.get(
        "/notes",
        params=params,
    )

    assert response.status_code == 422

@pytest.mark.parametrize(
        "skip , limit , expected_count",
        [
            (0 , 2 , 2),
            (1 , 2 , 2),
            (3 , 2, 1),
            (4 , 2 ,0),
        ],
)

def test_valid_pagination_params(
    client,
    skip,
    limit,
    expected_count,
):
    for i in range(1 , 5):
        response = client.post(
            "/notes",
            json = {"title" : f"Day53 Page {i}"},
        )
    response = client.get(
        "/notes",
        params = {
            "skip" : skip,
            "limit" : limit,
        },
    )
    assert response.status_code == 200

    assert len(response.json()["items"]) == expected_count
    assert response.json()["total"] == 4

def test_skip_beyond_total(client):
    for i in range(1 , 4):
        response = client.post(
            "/notes",
            json = {"title" : f"Day53 Note {i}"},
        )

        assert response.status_code == 201
    response = client.get(
        "/notes",
        params={
            "skip" : 100,
            "limit" : 10,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []

    assert data["total"] == 3

    assert data["skip"] == 100

    assert data["limit"] == 10

def test_no_matcing_notes(client):
    titles = [
        "Python Basics",
        "FastAPI Guide",
    ]
    response = client.get(
        "/notes",
        params = {
            "title" : "NoExisting"
        }
    )
    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []

    assert data["total"] == 0

def test_blank_title_means_no_filter(client):
    for title in ["Python" , "FastAPI" , "PostgreSQL"]:
        response = client.post(
            "/notes",
            json = {"title" : title}
        )

        assert response.status_code == 201
    response = client.get(
        "/notes",
        params = {"title" : ""}
    )
    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3
    assert len(data["items"]) == 3

def test_title_filter_strip(client):
    for title in ["Learn Python" , "FastAPI Guide"]:
        response = client.post(
            "/notes",
            json = {"title" : title}
        )

    response = client.get(
        "/notes",
        params = {"title" : "Python"}
    )

    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "Learn Python"
