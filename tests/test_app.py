from pathlib import Path
from app import create_app


def app_client(tmp_path: Path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite")})
    return app.test_client()


def test_health(tmp_path):
    assert app_client(tmp_path).get("/health").get_json()["status"] == "ok"


def test_register_then_chat(tmp_path):
    client = app_client(tmp_path)
    response = client.post("/register", data={"name": "Ava User", "email": "ava@example.com", "password": "secure-pass"})
    assert response.status_code == 302
    response = client.post("/api/chat", json={"message": "calculate 12 * 4"})
    assert response.get_json()["reply"] == "The answer is 48."
    assert len(client.get("/api/messages").get_json()["messages"]) == 2
