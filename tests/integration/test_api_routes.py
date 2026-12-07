# tests/integration/test_api_routes.py
import pytest
import requests
from uuid import uuid4
from app.models.user import User


def unique_user_payload():
    """Generate a unique user registration payload to avoid collisions across tests."""
    suffix = uuid4().hex[:8]
    return {
        "first_name": "Test",
        "last_name": "User",
        "email": f"user_{suffix}@example.com",
        "username": f"user_{suffix}",
        "password": "StrongPassword123!",
        "confirm_password": "StrongPassword123!"
    }


@pytest.fixture
def registered_user_headers(fastapi_server):
    """Register and log in a fresh user, returning (headers, user_payload)."""
    payload = unique_user_payload()
    reg_res = requests.post(f"{fastapi_server}auth/register", json=payload)
    assert reg_res.status_code == 201, reg_res.text

    login_res = requests.post(
        f"{fastapi_server}auth/login",
        json={"username": payload["username"], "password": payload["password"]}
    )
    assert login_res.status_code == 200, login_res.text
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}, payload


# ======================================================================================
# 1. User Registration & Login Integration Tests
# ======================================================================================

def test_user_register_login_and_db_persistence(fastapi_server, db_session):
    """Test registering a user, verifying persistence in Postgres, and logging in."""
    payload = unique_user_payload()

    # Register user
    reg_res = requests.post(f"{fastapi_server}auth/register", json=payload)
    assert reg_res.status_code == 201
    reg_data = reg_res.json()
    assert reg_data["username"] == payload["username"]
    assert reg_data["email"] == payload["email"]
    assert "password" not in reg_data

    # Verify user exists in Postgres DB
    db_session.expire_all()
    db_user = db_session.query(User).filter_by(username=payload["username"]).first()
    assert db_user is not None
    assert db_user.email == payload["email"]
    assert db_user.password != payload["password"]  # Password must be hashed

    # Duplicate registration fails with 400
    dup_res = requests.post(f"{fastapi_server}auth/register", json=payload)
    assert dup_res.status_code == 400

    # Login with valid credentials
    login_res = requests.post(
        f"{fastapi_server}auth/login",
        json={"username": payload["username"], "password": payload["password"]}
    )
    assert login_res.status_code == 200
    login_data = login_res.json()
    assert "access_token" in login_data
    assert login_data["token_type"] == "bearer"

    # Login via OAuth2 form endpoint (/auth/token)
    form_res = requests.post(
        f"{fastapi_server}auth/token",
        data={"username": payload["username"], "password": payload["password"]}
    )
    assert form_res.status_code == 200
    assert "access_token" in form_res.json()

    # Login with invalid password returns 401
    bad_login = requests.post(
        f"{fastapi_server}auth/login",
        json={"username": payload["username"], "password": "WrongPassword123!"}
    )
    assert bad_login.status_code == 401


def test_user_register_validation_errors(fastapi_server):
    """Test Pydantic validation errors on invalid registration payloads."""
    bad_payload = {
        "first_name": "Bad",
        "last_name": "User",
        "email": "not-an-email",
        "username": "ab",
        "password": "123",
        "confirm_password": "456"
    }
    res = requests.post(f"{fastapi_server}auth/register", json=bad_payload)
    assert res.status_code == 422


# ======================================================================================
# 2. Calculation BREAD Endpoints Integration Tests
# ======================================================================================

def test_calculations_bread_workflow(fastapi_server, registered_user_headers):
    """Test Add, Browse, Read, Edit, and Delete calculation endpoints end-to-end."""
    headers, _ = registered_user_headers

    # ADD (POST /calculations)
    create_res = requests.post(
        f"{fastapi_server}calculations",
        json={"type": "multiplication", "inputs": [4, 5, 2]},
        headers=headers
    )
    assert create_res.status_code == 201
    created = create_res.json()
    calc_id = created["id"]
    assert created["type"] == "multiplication"
    assert created["inputs"] == [4.0, 5.0, 2.0]
    assert created["result"] == 40.0

    # BROWSE (GET /calculations)
    browse_res = requests.get(f"{fastapi_server}calculations", headers=headers)
    assert browse_res.status_code == 200
    items = browse_res.json()
    assert isinstance(items, list)
    assert any(item["id"] == calc_id for item in items)

    # READ (GET /calculations/{id})
    read_res = requests.get(f"{fastapi_server}calculations/{calc_id}", headers=headers)
    assert read_res.status_code == 200
    assert read_res.json()["result"] == 40.0

    # EDIT (PUT /calculations/{id})
    edit_res = requests.put(
        f"{fastapi_server}calculations/{calc_id}",
        json={"inputs": [10, 3]},
        headers=headers
    )
    assert edit_res.status_code == 200
    edited = edit_res.json()
    assert edited["inputs"] == [10.0, 3.0]
    assert edited["result"] == 30.0

    # DELETE (DELETE /calculations/{id})
    delete_res = requests.delete(f"{fastapi_server}calculations/{calc_id}", headers=headers)
    assert delete_res.status_code == 204

    # Verify deleted item is no longer retrievable
    after_delete = requests.get(f"{fastapi_server}calculations/{calc_id}", headers=headers)
    assert after_delete.status_code == 404


def test_calculations_error_handling_and_isolation(fastapi_server, registered_user_headers):
    """Test error responses (401, 400, 422, 404) and cross-user access isolation."""
    headers_user1, _ = registered_user_headers

    # 1. Unauthorized access without token -> 401
    unauth = requests.get(f"{fastapi_server}calculations")
    assert unauth.status_code == 401

    # 2. Division by zero -> 422 (caught by Pydantic schema validator)
    div_zero = requests.post(
        f"{fastapi_server}calculations",
        json={"type": "division", "inputs": [25, 0]},
        headers=headers_user1
    )
    assert div_zero.status_code == 422

    # 3. Unsupported operation type -> 422
    invalid_type = requests.post(
        f"{fastapi_server}calculations",
        json={"type": "power", "inputs": [2, 8]},
        headers=headers_user1
    )
    assert invalid_type.status_code == 422

    # 4. Invalid UUID format -> 400
    bad_id = requests.get(f"{fastapi_server}calculations/invalid-uuid", headers=headers_user1)
    assert bad_id.status_code == 400

    # 5. Nonexistent UUID -> 404
    missing = requests.get(f"{fastapi_server}calculations/{uuid4()}", headers=headers_user1)
    assert missing.status_code == 404

    # 6. Cross-user isolation: User 2 cannot access User 1's calculation
    c_res = requests.post(
        f"{fastapi_server}calculations",
        json={"type": "addition", "inputs": [7, 8]},
        headers=headers_user1
    )
    calc_id = c_res.json()["id"]

    user2 = unique_user_payload()
    requests.post(f"{fastapi_server}auth/register", json=user2)
    u2_login = requests.post(
        f"{fastapi_server}auth/login",
        json={"username": user2["username"], "password": user2["password"]}
    )
    headers_user2 = {"Authorization": f"Bearer {u2_login.json()['access_token']}"}

    forbidden_read = requests.get(f"{fastapi_server}calculations/{calc_id}", headers=headers_user2)
    assert forbidden_read.status_code == 404