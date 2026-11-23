from day44_models import Day44Note

from day47_repository import create_note

def test_get_notes_uses_test_session(client, db_session):
    note = Day44Note(title="Day46 API test")

    db_session.add(note)
    db_session.flush()

    response = client.get("/notes")

    assert response.status_code == 200
    data = response.json()

    matching = [
    item for item in data["items"]
    if item["title"] == "Day46 API test"
    ]

    assert len(matching) == 1
    assert matching[0]["id"] == note.id


def test_create_note(client):

    response = client.post(
        "/notes",
        json={"title": "Day46 POST test"}
    )

    assert response.status_code == 201
    data = response.json()

    assert data["id"] is not None
    assert data["title"] == "Day46 POST test"

    get_response = client.get("/notes")

    assert get_response.status_code == 200

    notes = get_response.json()["items"]

    assert any(
        note["id"] == data["id"] and note["title"] == data["title"]
        for note in notes
    )

def test_create_note_invalid(client):
    response = client.post(
        "/notes",
        json={"title": ""}
    )

    assert response.status_code == 422

def test_create_note_whitespace(client):
    response = client.post(
        "/notes",
        json={"title": "   "}
    )

    assert response.status_code == 422

def test_create_duplicate_note(client):
    first = client.post(
        "/notes",
        json = {"title" : "Day48 Duplicate"}
    )

    second = client.post(
        "/notes",
        json = {"title" : "Day48 Duplicate"}
    )
    assert first.status_code == 201

    assert second.status_code == 409

    assert second.json()["detail"] == "笔记标题已存在"


import day47_service


def test_database_conflict_returns_409(client, monkeypatch):
    # 第一次请求正常创建笔记
    first = client.post(
        "/notes",
        json={"title": "Database Conflict"}
    )

    assert first.status_code == 201

    # 模拟 Service 预检查未发现重复
    with monkeypatch.context() as patch:
        patch.setattr(
            day47_service,
            "get_note_by_title",
            lambda db, title: None,
        )

        # 第二次请求尝试写入相同标题
        second = client.post(
            "/notes",
            json={"title": "Database Conflict"}
        )

    # 应由 PostgreSQL UNIQUE 约束触发冲突
    assert second.status_code == 409
    assert second.json()["detail"] == "笔记标题已存在"

    # 验证失败请求没有影响第一条笔记
    response = client.get("/notes")
    assert response.status_code == 200

    data = response.json()

    matching = [
    item for item in data["items"]
    if item["title"] == "Database Conflict"
    ]

    assert len(matching) == 1
    assert matching[0]["id"] == first.json()["id"]

def test_get_notes_pagination(client):
    for i in range(1, 5):
        response = client.post(
            "/notes",
            json={"title": f"API Page {i}"},
        )
        assert response.status_code == 201

    response = client.get("/notes?skip=1&limit=2")

    assert response.status_code == 200

    notes = response.json()["items"]

    assert len(notes) == 2

    assert notes[0]["title"] == "API Page 2"
    assert notes[1]["title"] == "API Page 3"


def test_invalid_pagination(client):
    response = client.get("/notes?skip=-1")

    assert response.status_code == 422

def test_get_notes_title_filter(client):
    titles = [
        "Learn Python",
        "Python Backend",
        "FastAPI Guide",
    ]

    for title in titles:
        response = client.post(
            "/notes",
            json={"title": title},
        )
        assert response.status_code == 201

    response = client.get(
        "/notes",
        params={"title": "Python"},
    )

    assert response.status_code == 200

    notes = response.json()["items"]
    result_titles = {note["title"] for note in notes}

    assert len(result_titles) == 2

    assert result_titles == {"Learn Python", "Python Backend"}

def test_get_notes_filter_with_pagination(client):
    titles = [
        "Python 1",
        "Python 2",
        "Python 3",
        "Python 4",
        "FastAPI Guide",
    ]

    for title in titles:
        response = client.post(
            "/notes",
            json={"title": title},
        )

    assert response.status_code == 201

    # 请求筛选 + 分页
    response = client.get(
        "/notes",
        params = {
            "title" : "Python",
            "skip" : 1,
            "limit" : 2,
        },
    )

    assert response.status_code == 200

    # 验证返回内容
    notes = response.json()["items"]

    assert len(notes) == 2

    assert [note["title"] for note in notes] == ["Python 2", "Python 3"]

def test_notes_page_response(client):
    for i in range(1, 4):
        response = client.post(
            "/notes",
            json={"title": f"Day52 Note {i}"},
        )
        assert response.status_code == 201

    response = client.get(
        "/notes",
        params={"skip": 1, "limit": 1},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3

    assert data["skip"] == 1

    assert data["limit"] == 1

    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "Day52 Note 2"

def test_notes_page_filtered_total(client):
    titles = [
        "Learn Python",
        "Python Backend",
        "Fastapi Guide"
    ]

    for title in titles:
        response = client.post(
            "/notes",
            json = {"title" : title}
        )

    response = client.get(
        "/notes",
        params = {
            "title" : "Python",
            "skip" : 0,
            "limit" : 1
        }
    )

    data = response.json()

    assert len(data["items"]) == 1

    assert data["total"] == 2
    assert data["skip"] == 0
    assert data["limit"] == 1

