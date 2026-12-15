"""
Tests the movie chat API's end-to-end functionality.
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_movie_chat_integration():
    response = client.post(
        "/api/chat",
        json={"message": "Tell me about Inception"}
    )

    assert response.status_code == 200

    data = response.json()

    assert "response" in data
    assert isinstance(data["response"], str)
    assert len(data["response"]) > 0