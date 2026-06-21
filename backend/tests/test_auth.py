"""End-to-end authentication tests for the FastAPI app.

The tests use the real HTTP layer through FastAPI's TestClient so they verify
request validation, dependency injection, repository behavior, and JWT auth
in one place.
"""

from __future__ import annotations

from datetime import timedelta

from starlette import status
from starlette.testclient import TestClient

from app.core.security import create_access_token


def registration_payload(
    *,
    full_name: str = "Jane Doe",
    email: str = "jane@example.com",
    password: str = "Password123",
) -> dict[str, str]:
    """Build a valid registration request body for reuse across tests."""

    return {
        "full_name": full_name,
        "email": email,
        "password": password,
    }


def login_payload(*, email: str, password: str) -> dict[str, str]:
    """Build the form payload expected by OAuth2PasswordRequestForm."""

    return {
        "username": email,
        "password": password,
    }


def auth_headers(token: str) -> dict[str, str]:
    """Attach a JWT bearer token to a request."""

    return {"Authorization": f"Bearer {token}"}


def register_user(client: TestClient, *, email: str, password: str = "Password123") -> dict[str, object]:
    """Create a user through the public API and return the JSON response."""

    response = client.post(
        "/auth/register",
        json=registration_payload(email=email, password=password),
    )
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()


# Registration tests


def test_register_user_success(client: TestClient) -> None:
    # Verifies that a new user can register and receives the public profile data back.
    # This matters because registration is the entry point for the entire auth flow.
    response = client.post(
        "/auth/register",
        json=registration_payload(),
    )

    assert response.status_code == status.HTTP_201_CREATED
    body = response.json()
    assert body["full_name"] == "Jane Doe"
    assert body["email"] == "jane@example.com"
    assert body["is_active"] is True
    assert isinstance(body["id"], int)
    assert "created_at" in body


def test_register_user_duplicate_email(client: TestClient) -> None:
    # Verifies that the API rejects a second account with the same email address.
    # This matters because duplicate accounts would break login guarantees and data integrity.
    register_user(client, email="jane@example.com")

    response = client.post(
        "/auth/register",
        json=registration_payload(email="jane@example.com"),
    )

    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.json()["detail"] == "Email is already registered"


def test_register_user_invalid_email(client: TestClient) -> None:
    # Verifies that request validation rejects malformed email addresses before hitting the service layer.
    # This matters because invalid identities should never reach persistence or auth logic.
    response = client.post(
        "/auth/register",
        json=registration_payload(email="not-an-email"),
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_register_user_missing_required_fields(client: TestClient) -> None:
    # Verifies that the API enforces the full required payload for registration.
    # This matters because incomplete user data should fail fast with clear validation errors.
    response = client.post("/auth/register", json={})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


# Login tests


def test_login_success(client: TestClient) -> None:
    # Verifies that a registered user can exchange credentials for a JWT.
    # This matters because the token is the basis for every protected request.
    register_user(client, email="jane@example.com", password="Password123")

    response = client.post(
        "/auth/login",
        data=login_payload(email="jane@example.com", password="Password123"),
    )

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str)
    assert body["access_token"]


def test_login_wrong_password(client: TestClient) -> None:
    # Verifies that the API does not issue tokens when the password is incorrect.
    # This matters because a wrong password should never be distinguishable from a valid account.
    register_user(client, email="jane@example.com", password="Password123")

    response = client.post(
        "/auth/login",
        data=login_payload(email="jane@example.com", password="wrong-password"),
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid email or password"
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_login_non_existent_user(client: TestClient) -> None:
    # Verifies that unknown email addresses are rejected during login.
    # This matters because the endpoint must not leak whether an account exists.
    response = client.post(
        "/auth/login",
        data=login_payload(email="missing@example.com", password="Password123"),
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid email or password"


def test_login_missing_credentials(client: TestClient) -> None:
    # Verifies that the form-based login endpoint enforces required username/password fields.
    # This matters because malformed authentication requests should fail before service execution.
    response = client.post("/auth/login", data={})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


# Current user tests


def test_current_user_with_valid_jwt(client: TestClient) -> None:
    # Verifies that a valid bearer token resolves to the current user's profile.
    # This matters because protected routes depend on JWT identity lookup.
    user = register_user(client, email="jane@example.com", password="Password123")

    login_response = client.post(
        "/auth/login",
        data=login_payload(email="jane@example.com", password="Password123"),
    )
    token = login_response.json()["access_token"]

    response = client.get("/users/me", headers=auth_headers(token))

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["id"] == user["id"]
    assert body["email"] == user["email"]
    assert body["full_name"] == user["full_name"]


def test_current_user_missing_token(client: TestClient) -> None:
    # Verifies that protected endpoints reject requests without an Authorization header.
    # This matters because unauthenticated traffic must not access private user data.
    response = client.get("/users/me")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Not authenticated"


def test_current_user_invalid_token(client: TestClient) -> None:
    # Verifies that malformed JWTs are rejected by the auth dependency.
    # This matters because clients may send corrupted or tampered tokens.
    response = client.get(
        "/users/me",
        headers=auth_headers("this-is-not-a-valid-token"),
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Could not validate credentials"
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_current_user_expired_token(client: TestClient) -> None:
    # Verifies that an expired JWT is treated as invalid credentials.
    # This matters because token expiration is a core security control for session lifetime.
    user = register_user(client, email="jane@example.com", password="Password123")
    expired_token = create_access_token(
        {"sub": str(user["id"])},
        expires_delta=timedelta(minutes=-1),
    )

    response = client.get("/users/me", headers=auth_headers(expired_token))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Could not validate credentials"