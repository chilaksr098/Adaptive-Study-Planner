"""Tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient
from src.api.app import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_list_users_empty():
    """Test listing users when none exist."""
    response = client.get("/users")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_user():
    """Test user creation."""
    response = client.post("/users", json={"name": "Test User"})
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["name"] == "Test User"


def test_create_user_invalid():
    """Test user creation with invalid data."""
    response = client.post("/users", json={})
    assert response.status_code == 422  # Validation error


def test_init_demo():
    """Test demo initialization."""
    response = client.post("/init_demo")
    assert response.status_code == 200
    data = response.json()
    assert "user_id" in data
    assert "items_created" in data
    assert data["items_created"] == 20


def test_get_queue_nonexistent_user():
    """Test getting queue for non-existent user."""
    response = client.get("/user/99999/queue")
    assert response.status_code == 404


def test_submit_answer_invalid_quality():
    """Test submitting answer with invalid quality."""
    # First create a user and item
    demo_response = client.post("/init_demo")
    user_id = demo_response.json()["user_id"]
    
    queue_response = client.get(f"/user/{user_id}/queue")
    if queue_response.status_code == 200 and queue_response.json()["items"]:
        item_id = queue_response.json()["items"][0]["item_id"]
        
        # Try invalid quality
        response = client.post(
            f"/user/{user_id}/answer",
            json={"item_id": item_id, "quality": 10},  # Invalid
        )
        assert response.status_code == 422  # Validation error


def test_get_stats_nonexistent_user():
    """Test getting stats for non-existent user."""
    response = client.get("/user/99999/stats")
    assert response.status_code == 404

