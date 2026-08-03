import pytest

from flask import Flask
from flask_restful import Api

from auth_routes import (
    CurrentUserResource,
    LoginResource,
    LogoutResource,
    RefreshResource,
    RegisterResource
)
from config import TestConfig
from extensions import bcrypt, db, jwt
from models import TokenBlocklist
from task_routes import (
    TaskListResource,
    TaskResource
)


@pytest.fixture()
def app():
    test_app = Flask(__name__)
    test_app.config.from_object(TestConfig)

    db.init_app(test_app)
    bcrypt.init_app(test_app)
    jwt.init_app(test_app)

    test_api = Api(test_app)

    # Authentication routes
    test_api.add_resource(
        RegisterResource,
        "/auth/register"
    )

    test_api.add_resource(
        LoginResource,
        "/auth/login"
    )

    test_api.add_resource(
        RefreshResource,
        "/auth/refresh"
    )

    test_api.add_resource(
        CurrentUserResource,
        "/auth/me"
    )

    test_api.add_resource(
        LogoutResource,
        "/auth/logout"
    )

    # Task routes
    test_api.add_resource(
        TaskListResource,
        "/tasks"
    )

    test_api.add_resource(
        TaskResource,
        "/tasks/<int:task_id>"
    )

    @jwt.token_in_blocklist_loader
    def token_is_revoked(jwt_header, jwt_payload):
        jti = jwt_payload["jti"]

        revoked_token = TokenBlocklist.query.filter_by(
            jti=jti
        ).first()

        return revoked_token is not None

    @jwt.unauthorized_loader
    def missing_token(reason):
        return {
            "error": "Authentication required.",
            "details": reason
        }, 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return {
            "error": "Invalid token.",
            "details": reason
        }, 422

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_payload):
        return {
            "error": "Token has expired."
        }, 401

    @jwt.revoked_token_loader
    def revoked_token(jwt_header, jwt_payload):
        return {
            "error": "Token has been revoked."
        }, 401

    with test_app.app_context():
        db.create_all()

        yield test_app

        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    
    return app.test_client()


def register_user(
    client,
    username="alice",
    email="alice@example.com",
    password="Password123!"
):

    return client.post(
        "/auth/register",
        json={
            "username": username,
            "email": email,
            "password": password
        }
    )


def login_user(
    client,
    email="alice@example.com",
    password="Password123!"
):
    
    return client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password
        }
    )


def register_and_login(
    client,
    username="alice",
    email="alice@example.com",
    password="Password123!"
):
    
    register_response = register_user(
        client,
        username=username,
        email=email,
        password=password
    )

    assert register_response.status_code == 201

    login_response = login_user(
        client,
        email=email,
        password=password
    )

    assert login_response.status_code == 200

    data = login_response.get_json()

    return {
        "access_token": data["access_token"],
        "refresh_token": data["refresh_token"]
    }


@pytest.fixture()
def tokens(client):
    """Register Alice and provide her tokens."""

    return register_and_login(client)


@pytest.fixture()
def auth_header(tokens):
    """Return an access-token Authorization header."""

    return {
        "Authorization": (
            f'Bearer {tokens["access_token"]}'
        )
    }