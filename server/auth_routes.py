import re

from flask import request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt,
    get_jwt_identity,
    jwt_required
)
from flask_restful import Resource
from sqlalchemy import or_

from extensions import db
from models import TokenBlocklist, User


EMAIL_PATTERN = re.compile(
    r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
)


def clean_email(value):
    """Remove spaces and convert an email to lowercase."""

    return str(value or "").strip().lower()


class RegisterResource(Resource):

    def post(self):
        data = request.get_json(silent=True) or {}

        username = str(data.get("username", "")).strip()
        email = clean_email(data.get("email"))
        password = data.get("password", "")

        errors = {}

        if len(username) < 3:
            errors["username"] = (
                "Username must contain at least 3 characters."
            )

        if not EMAIL_PATTERN.match(email):
            errors["email"] = (
                "A valid email address is required."
            )

        if not isinstance(password, str) or len(password) < 8:
            errors["password"] = (
                "Password must contain at least 8 characters."
            )

        if errors:
            return {"errors": errors}, 400

        duplicate = User.query.filter(
            or_(
                User.username.ilike(username),
                User.email == email
            )
        ).first()

        if duplicate:
            if duplicate.email == email:
                field = "email"
            else:
                field = "username"

            return {
                "error": f"That {field} is already registered."
            }, 409

        user = User(
            username=username,
            email=email
        )

        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        return {
            "message": "Registration successful.",
            "user": user.to_dict()
        }, 201


class LoginResource(Resource):

    def post(self):
        data = request.get_json(silent=True) or {}

        # Users can log in with either an email or username.
        login_value = str(
            data.get("email")
            or data.get("username")
            or ""
        ).strip()

        password = data.get("password", "")

        user = User.query.filter(
            or_(
                User.email == login_value.lower(),
                User.username.ilike(login_value)
            )
        ).first()

        if not user or not user.check_password(password):
            return {
                "error": "Invalid login credentials."
            }, 401

        # Flask-JWT-Extended expects the subject to be a string.
        identity = str(user.id)

        access_token = create_access_token(
            identity=identity
        )

        refresh_token = create_refresh_token(
            identity=identity
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": user.to_dict()
        }, 200


class RefreshResource(Resource):

    @jwt_required(refresh=True)
    def post(self):
        user_id = get_jwt_identity()

        new_access_token = create_access_token(
            identity=user_id
        )

        return {
            "access_token": new_access_token
        }, 200


class CurrentUserResource(Resource):

    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())

        user = db.session.get(User, user_id)

        if not user:
            return {
                "error": "User no longer exists."
            }, 404

        return {
            "user": user.to_dict()
        }, 200


class LogoutResource(Resource):

    @jwt_required(verify_type=False)
    def delete(self):
        token = get_jwt()

        revoked_token = TokenBlocklist(
            jti=token["jti"],
            token_type=token["type"]
        )

        db.session.add(revoked_token)
        db.session.commit()

        return {
            "message": (
                f'{token["type"].capitalize()} token revoked.'
            )
        }, 200