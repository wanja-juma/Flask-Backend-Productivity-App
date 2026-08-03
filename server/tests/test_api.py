from conftest import (
    login_user,
    register_and_login,
    register_user
)
from models import Task, TokenBlocklist, User
from extensions import db


class TestAuthentication:

    def test_register_user(self, client):
        response = register_user(client)

        assert response.status_code == 201

        data = response.get_json()

        assert data["message"] == "Registration successful."
        assert data["user"]["username"] == "wanja"
        assert data["user"]["email"] == "wanja@juma.com"

        assert "password" not in data["user"]
        assert "password_hash" not in data["user"]

    def test_password_is_hashed(self, client, app):
        register_user(client)

        with app.app_context():
            user = User.query.filter_by(
                email="wanja@juma.com"
            ).first()

            assert user is not None

    
            assert user.password_hash != "Password123!"

            assert user.check_password("Password123!") is True
            assert user.check_password("WrongPassword") is False

    def test_duplicate_email_is_rejected(self, client):
        first_response = register_user(client)

        second_response = register_user(
            client,
            username="another-user",
            email="wanja@juma.com"
        )

        assert first_response.status_code == 201
        assert second_response.status_code == 409

    def test_login_returns_jwt_tokens(self, client):
        register_user(client)

        response = login_user(client)

        assert response.status_code == 200

        data = response.get_json()

        assert "access_token" in data
        assert "refresh_token" in data
        assert data["user"]["email"] == "wanja@juma.com"

    def test_invalid_login_is_rejected(self, client):
        register_user(client)

        response = login_user(
            client,
            password="WrongPassword"
        )

        assert response.status_code == 401
        assert response.get_json()["error"] == (
            "Invalid login credentials."
        )

    def test_get_current_user(self, client, auth_header):
        response = client.get(
            "/auth/me",
            headers=auth_header
        )

        assert response.status_code == 200

        data = response.get_json()

        assert data["user"]["username"] == "wanja"
        assert data["user"]["email"] == "wanja@juma.com"

    def test_refresh_access_token(self, client, tokens):
        refresh_header = {
            "Authorization": (
                f'Bearer {tokens["refresh_token"]}'
            )
        }

        response = client.post(
            "/auth/refresh",
            headers=refresh_header
        )

        assert response.status_code == 200
        assert "access_token" in response.get_json()

    def test_logout_revokes_token(
        self,
        client,
        auth_header,
        app
    ):
        logout_response = client.delete(
            "/auth/logout",
            headers=auth_header
        )

        assert logout_response.status_code == 200

        with app.app_context():
            assert TokenBlocklist.query.count() == 1

        tasks_response = client.get(
            "/tasks",
            headers=auth_header
        )

        assert tasks_response.status_code == 401


class TestTaskProtection:

    def test_tasks_require_authentication(self, client):
        response = client.get("/tasks")

        assert response.status_code == 401

    def test_create_task(self, client, auth_header, app):
        response = client.post(
            "/tasks",
            headers=auth_header,
            json={
                "title": "Build the backend",
                "description": "Create the Flask API",
                "completed": False
            }
        )

        assert response.status_code == 201

        data = response.get_json()
        task = data["task"]

        assert task["title"] == "Build the backend"
        assert task["description"] == "Create the Flask API"
        assert task["completed"] is False

        with app.app_context():
            saved_task = Task.query.first()

            assert saved_task is not None
            assert saved_task.user_id == 1

    def test_create_task_requires_title(
        self,
        client,
        auth_header
    ):
        response = client.post(
            "/tasks",
            headers=auth_header,
            json={
                "description": "This task has no title."
            }
        )

        assert response.status_code == 400
        assert "title" in response.get_json()["errors"]

    def test_get_owned_task(self, client, auth_header):
        create_response = client.post(
            "/tasks",
            headers=auth_header,
            json={
                "title": "Private task",
                "description": "Only Alice should see this."
            }
        )

        task_id = create_response.get_json()["task"]["id"]

        response = client.get(
            f"/tasks/{task_id}",
            headers=auth_header
        )

        assert response.status_code == 200
        assert response.get_json()["task"]["title"] == (
            "Private task"
        )

    def test_update_owned_task(self, client, auth_header):
        create_response = client.post(
            "/tasks",
            headers=auth_header,
            json={
                "title": "Incomplete task",
                "description": "Complete this later."
            }
        )

        task_id = create_response.get_json()["task"]["id"]

        update_response = client.patch(
            f"/tasks/{task_id}",
            headers=auth_header,
            json={
                "title": "Completed task",
                "completed": True
            }
        )

        assert update_response.status_code == 200

        updated_task = update_response.get_json()["task"]

        assert updated_task["title"] == "Completed task"
        assert updated_task["completed"] is True

    def test_delete_owned_task(
        self,
        client,
        auth_header,
        app
    ):
        create_response = client.post(
            "/tasks",
            headers=auth_header,
            json={
                "title": "Delete this task"
            }
        )

        task_id = create_response.get_json()["task"]["id"]

        delete_response = client.delete(
            f"/tasks/{task_id}",
            headers=auth_header
        )

        assert delete_response.status_code == 204

        with app.app_context():
            assert Task.query.get(task_id) is None

    def test_user_cannot_access_another_users_task(
        self,
        client
    ):
        wanja_tokens = register_and_login(
            client,
            username="wanja",
            email="wanja@juma.com"
        )

        wanja_header = {
            "Authorization": (
                f'Bearer {wanja_tokens["access_token"]}'
            )
        }

        create_response = client.post(
            "/tasks",
            headers=wanja_header,
            json={
                "title": "Wanja's private task"
            }
        )

        task_id = create_response.get_json()["task"]["id"]

        dan_tokens = register_and_login(
            client,
            username="Danny",
            email="dan@danny.com"
        )

        dan_header = {
            "Authorization": (
                f'Bearer {dan_tokens["access_token"]}'
            )
        }

        get_response = client.get(
            f"/tasks/{task_id}",
            headers=dan_header
        )

        patch_response = client.patch(
            f"/tasks/{task_id}",
            headers=dan_header,
            json={
                "title": "Dan changed this"
            }
        )

        delete_response = client.delete(
            f"/tasks/{task_id}",
            headers=dan_header
        )

        assert get_response.status_code == 404
        assert patch_response.status_code == 404
        assert delete_response.status_code == 404


class TestTaskPagination:

    def test_task_list_is_paginated(
        self,
        client,
        auth_header
    ):
        for number in range(5):
            response = client.post(
                "/tasks",
                headers=auth_header,
                json={
                    "title": f"Task {number + 1}",
                    "description": (
                        f"Description for task {number + 1}"
                    )
                }
            )

            assert response.status_code == 201

        response = client.get(
            "/tasks?page=2&per_page=2",
            headers=auth_header
        )

        assert response.status_code == 200

        data = response.get_json()

        assert len(data["tasks"]) == 2
        assert data["pagination"]["page"] == 2
        assert data["pagination"]["per_page"] == 2
        assert data["pagination"]["total_items"] == 5
        assert data["pagination"]["total_pages"] == 3
        assert data["pagination"]["has_next"] is True
        assert data["pagination"]["has_previous"] is True

    def test_task_list_only_contains_current_users_tasks(
        self,
        client
    ):
        wanja_tokens = register_and_login(
            client,
            username="wanja",
            email="wanja@juma.com"
        )

        wanja_header = {
            "Authorization": (
                f'Bearer {wanja_tokens["access_token"]}'
            )
        }

        client.post(
            "/tasks",
            headers=wanja_header,
            json={
                "title": "Wanja's task"
            }
        )

        dan_tokens = register_and_login(
            client,
            username="Danny",
            email="dan@danny.com"
        )

        dan_header = {
            "Authorization": (
                f'Bearer {dan_tokens["access_token"]}'
            )
        }

        client.post(
            "/tasks",
            headers=dan_header,
            json={
                "title": "Dan's task"
            }
        )

        response = client.get(
            "/tasks",
            headers=wanja_header
        )

        assert response.status_code == 200

        data = response.get_json()

        assert data["pagination"]["total_items"] == 1
        assert len(data["tasks"]) == 1
        assert data["tasks"][0]["title"] == "Wanja's task"