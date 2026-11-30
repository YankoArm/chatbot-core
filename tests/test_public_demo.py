from fastapi.testclient import TestClient

from scripts.public_demo import WIDGET_ID, create_app


def start_session(client):
    response = client.post(
        f"/webchat/api/{WIDGET_ID}/session",
        headers={"Origin": "http://testserver"},
    )
    assert response.status_code == 201
    return response.json()["session_token"]


def test_landing_presents_easy_app_code():
    with TestClient(create_app()) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert "Easy App Code" in response.text
        assert "peluquer" not in response.text.lower()
        assert response.headers["Cache-Control"] == "no-store"


def test_widget_can_be_embedded_in_same_origin():
    with TestClient(create_app()) as client:
        response = client.get(f"/webchat/widget/{WIDGET_ID}")
        assert response.status_code == 200
        assert response.headers["Content-Security-Policy"] == (
            "frame-ancestors 'self'"
        )


def test_sessions_receive_different_tokens():
    with TestClient(create_app()) as client:
        first = start_session(client)
        second = start_session(client)
        assert first != second


def test_assistant_replies_with_real_engine():
    with TestClient(create_app()) as client:
        token = start_session(client)
        response = client.post(
            f"/webchat/api/{WIDGET_ID}/message",
            json={"session_token": token, "message": "Hola"},
        )
        assert response.status_code == 200
        assert "Easy App Code" in response.json()["response"]


def test_unknown_session_cannot_send_messages():
    with TestClient(create_app()) as client:
        response = client.post(
            f"/webchat/api/{WIDGET_ID}/message",
            json={"session_token": "x" * 43, "message": "Hola"},
        )
        assert response.status_code == 404


def test_demo_does_not_expose_admin_or_whatsapp_routes():
    with TestClient(create_app()) as client:
        for path in ["/admin", "/docs", "/openapi.json"]:
            assert client.get(path).status_code == 404
        assert client.post("/webhook", json={}).status_code == 404


def test_message_length_is_limited():
    with TestClient(create_app()) as client:
        token = start_session(client)
        response = client.post(
            f"/webchat/api/{WIDGET_ID}/message",
            json={"session_token": token, "message": "x" * 1201},
        )
        assert response.status_code == 422
