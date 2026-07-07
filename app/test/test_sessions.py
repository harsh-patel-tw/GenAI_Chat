import pytest
from fastapi.testclient import TestClient
from fastapi import FastAPI
from app.routers.sessions import router  # Adjust this import path to match your app structure
from app.data import session_store, chat_store

app = FastAPI()
app.include_router(router)

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_stores():
    """Fixture to reset the mock database stores before every single test."""
    session_store.clear()
    chat_store.clear()
    yield


# TESTS FOR: POST / (generate_session)
def test_generate_session_success():
    payload = {"session_user": " Alice Smith "}
    response = client.post("/", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == 1
    # Check that normalization works (lowercase, stripped, no spaces)
    assert data["session_user"] == "alicesmith"
    assert len(session_store) == 1


def test_generate_session_missing_user():
    payload = {"session_user": ""}
    response = client.post("/", json=payload)

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username"


# TESTS FOR: POST /{session_id}/messages (send_message)
def test_send_message_success():
    # Pre-populate a session so the ID exists
    client.post("/", json={"session_user": "test_user"})

    message_payload = {"role": "user", "content": "Hello AI!"}
    response = client.post("/1/messages", json=message_payload)

    assert response.status_code == 201
    # Your endpoint returns the full chat_store dict
    data = response.json()
    assert "1" in data  # JSON keys turn integers into strings
    assert data["1"][0]["content"] == "Hello AI!"


def test_send_message_session_not_found():
    message_payload = {"role": "user", "content": "Hello AI!"}
    response = client.post("/99/messages", json=message_payload)

    assert response.status_code == 404
    assert response.json()["detail"] == "Session not found"


# TESTS FOR: GET /{session_id}/messages (get_messages)
def test_get_messages_full_history_success():
    # Setup: Create session and add a message
    client.post("/", json={"session_user": "user1"})
    client.post("/1/messages", json={"role": "user", "content": "Hi"})

    response = client.get("/1/messages")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["content"] == "Hi"


def test_get_messages_filtered_by_role_success():
    # Setup: Create session and add multiple messages with different roles
    client.post("/", json={"session_user": "user1"})
    client.post("/1/messages", json={"role": "user", "content": "Question"})
    client.post("/1/messages", json={"role": "assistant", "content": "Answer"})

    # Request only 'user' role
    response = client.get("/1/messages?role=user")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["role"] == "user"


def test_get_messages_session_not_found():
    response = client.get("/99/messages")
    assert response.status_code == 404
    assert response.json()["detail"] == "Session not found"


def test_get_messages_no_chats_found():
    # Session exists, but has no messages yet
    client.post("/", json={"session_user": "user1"})

    response = client.get("/1/messages")
    assert response.status_code == 404
    assert response.json()["detail"] == "Chats not found"
