"""End-to-end tests for the /tasks endpoints.

Each test goes through the real HTTP layer (FastAPI's TestClient) so it checks
validation, authentication, authorization and persistence together.
"""

from __future__ import annotations

from starlette import status
from starlette.testclient import TestClient


def create_user_and_token(client: TestClient, *, email: str, password: str = "Password123") -> str:
    """Register a user through the API, log in and return the bearer token."""

    register = client.post(
        "/auth/register",
        json={"full_name": "Test User", "email": email, "password": password},
    )
    assert register.status_code == status.HTTP_201_CREATED

    login = client.post("/auth/login", data={"username": email, "password": password})
    assert login.status_code == status.HTTP_200_OK
    return login.json()["access_token"]


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def create_task(client: TestClient, token: str, **payload: object) -> dict[str, object]:
    body = {"title": "Write tests", **payload}
    response = client.post("/tasks", json=body, headers=auth_headers(token))
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()


# Authentication


def test_tasks_require_authentication(client: TestClient) -> None:
    # Every task endpoint must reject requests that carry no token.
    assert client.get("/tasks").status_code == status.HTTP_401_UNAUTHORIZED
    assert client.post("/tasks", json={"title": "x"}).status_code == status.HTTP_401_UNAUTHORIZED
    assert client.get("/tasks/1").status_code == status.HTTP_401_UNAUTHORIZED
    assert client.patch("/tasks/1", json={"title": "x"}).status_code == status.HTTP_401_UNAUTHORIZED
    assert client.delete("/tasks/1").status_code == status.HTTP_401_UNAUTHORIZED


# Create


def test_create_task_success_uses_defaults(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")

    task = create_task(client, token, title="  Buy milk  ", description="  2 litres  ")

    # Title and description are trimmed, and the status defaults to TODO.
    assert task["title"] == "Buy milk"
    assert task["description"] == "2 litres"
    assert task["status"] == "TODO"
    assert isinstance(task["id"], int)


def test_create_task_rejects_blank_title(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")

    response = client.post("/tasks", json={"title": "   "}, headers=auth_headers(token))

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["detail"] == "Task title is required"


def test_create_task_rejects_invalid_status(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")

    response = client.post(
        "/tasks",
        json={"title": "x", "status": "ARCHIVED"},
        headers=auth_headers(token),
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


# Read


def test_get_task_by_id(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")
    task = create_task(client, token)

    response = client.get(f"/tasks/{task['id']}", headers=auth_headers(token))

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == task["id"]


def test_get_missing_task_returns_404(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")

    response = client.get("/tasks/9999", headers=auth_headers(token))

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == "Task not found"


# Update


def test_update_task_changes_only_given_fields(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")
    task = create_task(client, token, title="Original", description="Keep me")

    response = client.patch(
        f"/tasks/{task['id']}",
        json={"status": "DONE"},
        headers=auth_headers(token),
    )

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["status"] == "DONE"
    assert body["title"] == "Original"
    assert body["description"] == "Keep me"


def test_update_task_rejects_blank_title(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")
    task = create_task(client, token)

    response = client.patch(
        f"/tasks/{task['id']}",
        json={"title": "   "},
        headers=auth_headers(token),
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# Delete


def test_delete_task_then_it_is_gone(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")
    task = create_task(client, token)

    delete = client.delete(f"/tasks/{task['id']}", headers=auth_headers(token))
    get_again = client.get(f"/tasks/{task['id']}", headers=auth_headers(token))

    assert delete.status_code == status.HTTP_204_NO_CONTENT
    assert get_again.status_code == status.HTTP_404_NOT_FOUND


# Authorization: users must never see or change each other's tasks


def test_user_cannot_access_another_users_task(client: TestClient) -> None:
    owner_token = create_user_and_token(client, email="owner@example.com")
    other_token = create_user_and_token(client, email="other@example.com")
    task = create_task(client, owner_token, title="Private")
    url = f"/tasks/{task['id']}"

    # The task exists, but another user gets 404 instead of data, so it does not leak.
    assert client.get(url, headers=auth_headers(other_token)).status_code == status.HTTP_404_NOT_FOUND
    assert (
        client.patch(url, json={"title": "Hacked"}, headers=auth_headers(other_token)).status_code
        == status.HTTP_404_NOT_FOUND
    )
    assert client.delete(url, headers=auth_headers(other_token)).status_code == status.HTTP_404_NOT_FOUND

    # The owner's task is untouched.
    still_there = client.get(url, headers=auth_headers(owner_token))
    assert still_there.status_code == status.HTTP_200_OK
    assert still_there.json()["title"] == "Private"


def test_list_only_returns_own_tasks(client: TestClient) -> None:
    owner_token = create_user_and_token(client, email="owner@example.com")
    other_token = create_user_and_token(client, email="other@example.com")
    create_task(client, owner_token, title="Mine")
    create_task(client, other_token, title="Theirs")

    response = client.get("/tasks", headers=auth_headers(owner_token))

    assert response.status_code == status.HTTP_200_OK
    titles = [item["title"] for item in response.json()["items"]]
    assert titles == ["Mine"]


# List: filtering, pagination, sorting


def test_list_filters_by_status(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")
    create_task(client, token, title="Todo task", status="TODO")
    create_task(client, token, title="Done task", status="DONE")

    response = client.get("/tasks", params={"status": "DONE"}, headers=auth_headers(token))

    body = response.json()
    assert body["total"] == 1
    assert [item["title"] for item in body["items"]] == ["Done task"]


def test_list_pagination_metadata(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")
    for index in range(5):
        create_task(client, token, title=f"Task {index}")

    response = client.get("/tasks", params={"page": 2, "page_size": 2}, headers=auth_headers(token))

    body = response.json()
    assert body["total"] == 5
    assert body["page"] == 2
    assert body["page_size"] == 2
    assert body["total_pages"] == 3
    assert len(body["items"]) == 2


def test_list_empty_returns_zero_pages(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")

    body = client.get("/tasks", headers=auth_headers(token)).json()

    assert body["items"] == []
    assert body["total"] == 0
    assert body["total_pages"] == 0


def test_list_sort_order(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")
    first = create_task(client, token, title="First")
    second = create_task(client, token, title="Second")

    asc = client.get("/tasks", params={"sort_order": "asc"}, headers=auth_headers(token)).json()
    desc = client.get("/tasks", params={"sort_order": "desc"}, headers=auth_headers(token)).json()

    assert [item["id"] for item in asc["items"]] == [first["id"], second["id"]]
    assert [item["id"] for item in desc["items"]] == [second["id"], first["id"]]


def test_list_rejects_invalid_query_params(client: TestClient) -> None:
    token = create_user_and_token(client, email="a@example.com")
    headers = auth_headers(token)

    assert client.get("/tasks", params={"page": 0}, headers=headers).status_code == 422
    assert client.get("/tasks", params={"page_size": 101}, headers=headers).status_code == 422
    assert client.get("/tasks", params={"sort_by": "title"}, headers=headers).status_code == 422
    assert client.get("/tasks", params={"status": "NOPE"}, headers=headers).status_code == 422