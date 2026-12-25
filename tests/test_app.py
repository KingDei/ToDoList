import re

import pytest

@pytest.fixture()
def client(monkeypatch):
    # SQLAlchemy binds the engine when app is imported.
    monkeypatch.setenv("DATABASE_URL", "sqlite://")
    from app import app, db

    app.config.update(TESTING=True, SECRET_KEY="test-secret-key", WTF_CSRF_ENABLED=True)
    with app.app_context():
        if str(db.engine.url) != "sqlite://":
            raise RuntimeError("Tests require an in-memory database")
        db.create_all()

    # Every request needs its own Flask context, including after login.
    yield app.test_client()

    with app.app_context():
        db.session.remove()
        db.drop_all()


def csrf_token(client, path):
    response = client.get(path)
    match = re.search(rb'name="csrf_token" value="([^"]+)"', response.data)
    if not match:
        match = re.search(rb'<meta name="csrf-token" content="([^"]+)"', response.data)
    assert match, f"CSRF token missing from {path}"
    return match.group(1).decode()


def register(client, username="alice"):
    token = csrf_token(client, "/registro")
    return client.post("/registro", data={"username": username, "password": "a-secure-password", "csrf_token": token}, follow_redirects=True)


def login(client, username="alice"):
    token = csrf_token(client, "/login")
    return client.post("/login", data={"username": username, "password": "a-secure-password", "csrf_token": token}, follow_redirects=True)


def test_tasks_require_authentication(client):
    assert client.get("/api/tareas").status_code == 401


def test_user_can_register_login_and_create_task(client):
    register(client)
    login(client)
    response = client.post("/api/agregar", json={"tarea": "Write documentation", "prioridad": "Alta"}, headers={"X-CSRFToken": csrf_token(client, "/")})
    assert response.status_code == 201
    assert response.get_json()["tareas"][0]["texto"] == "Write documentation"


def test_users_cannot_read_each_others_tasks(client):
    register(client, "alice")
    login(client, "alice")
    created = client.post("/api/agregar", json={"tarea": "Alice private task", "prioridad": "Media"}, headers={"X-CSRFToken": csrf_token(client, "/")})
    assert created.status_code == 201
    task_id = created.get_json()["tareas"][0]["id"]
    token = csrf_token(client, "/")
    assert client.post("/logout", data={"csrf_token": token}).status_code == 302
    assert client.get("/api/tareas").status_code == 401
    register(client, "bob")
    login(client, "bob")
    response = client.get("/api/tareas")
    assert response.status_code == 200
    assert response.get_json()["tareas"] == []
    for action in ("editar", "completar", "eliminar"):
        result = client.post(
            f"/api/{action}/{task_id}", json={"texto": "Changed"},
            headers={"X-CSRFToken": csrf_token(client, "/")},
        )
        assert result.status_code == 404


def test_api_rejects_requests_without_csrf_token(client):
    register(client)
    login(client)
    response = client.post("/api/agregar", json={"tarea": "forged request", "prioridad": "Alta"})
    assert response.status_code == 400


def test_task_text_is_validated(client):
    register(client)
    login(client)
    response = client.post("/api/agregar", json={"tarea": " ", "prioridad": "Alta"}, headers={"X-CSRFToken": csrf_token(client, "/")})
    assert response.status_code == 400
    assert response.is_json


def test_edit_preserves_date_until_explicitly_cleared(client):
    register(client)
    login(client)
    headers = {"X-CSRFToken": csrf_token(client, "/")}
    created = client.post("/api/agregar", json={"tarea": "Plan", "fecha": "2030-01-02"}, headers=headers)
    assert created.status_code == 201
    task_id = created.get_json()["tareas"][0]["id"]
    url = f"/api/editar/{task_id}"
    edited = client.post(url, json={"texto": "New plan"}, headers=headers)
    task = edited.get_json()["tareas"][0]
    assert task["texto"] == "New plan"
    assert task["fecha_vencimiento"] == "2030-01-02"
    cleared = client.post(url, json={"texto": "New plan", "fecha": ""}, headers=headers)
    assert not cleared.get_json()["tareas"][0]["fecha_vencimiento"]



def test_malformed_task_payloads(client):
    register(client)
    login(client)
    headers = {"X-CSRFToken": csrf_token(client, "/")}
    added = client.post("/api/agregar", json={"tarea": "Original"}, headers=headers)
    task_id = added.get_json()["tareas"][0]["id"]
    for url, key in [("/api/agregar", "tarea"), (f"/api/editar/{task_id}", "texto")]:
        for payload in [[1], {key: 4}, {key: "test", "prioridad": []}, {key: "x", "fecha": False}]:
            result = client.post(url, json=payload, headers=headers)
            assert result.status_code == 400 and result.is_json
    assert [t["texto"] for t in client.get("/api/tareas").get_json()["tareas"]] == ["Original"]


def test_private_response_headers(client):
    register(client)
    login(client)
    for path in ("/", "/api/tareas"):
        response = client.get(path)
        assert response.headers["Cache-Control"] == "no-store"
        assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
