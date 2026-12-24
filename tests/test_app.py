import pytest

from app import app, db


@pytest.fixture()
def client():
    app.config.update(TESTING=True, SECRET_KEY="test-secret-key", SQLALCHEMY_DATABASE_URI="sqlite://")
    with app.app_context():
        db.drop_all()
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def register(client, username="alice"):
    return client.post("/registro", data={"username": username, "password": "a-secure-password"}, follow_redirects=True)


def login(client, username="alice"):
    return client.post("/login", data={"username": username, "password": "a-secure-password"}, follow_redirects=True)


def test_tasks_require_authentication(client):
    assert client.get("/api/tareas").status_code == 401


def test_user_can_register_login_and_create_task(client):
    register(client)
    login(client)
    response = client.post("/api/agregar", json={"tarea": "Write documentation", "prioridad": "Alta"})
    assert response.status_code == 201
    assert response.get_json()["tareas"][0]["texto"] == "Write documentation"


def test_users_cannot_read_each_others_tasks(client):
    register(client, "alice")
    login(client, "alice")
    client.post("/api/agregar", json={"tarea": "Alice private task", "prioridad": "Media"})
    client.post("/logout")
    register(client, "bob")
    login(client, "bob")
    response = client.get("/api/tareas")
    assert response.status_code == 200
    assert response.get_json()["tareas"] == []


def test_task_text_is_validated(client):
    register(client)
    login(client)
    response = client.post("/api/agregar", json={"tarea": " ", "prioridad": "Alta"})
    assert response.status_code == 400
