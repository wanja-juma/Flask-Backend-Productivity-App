from flask import Flask
from flask_cors import CORS
from flask_restful import Api

from config import Config
from extensions import (
    bcrypt,
    db,
    jwt,
    migrate
)


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    jwt.init_app(app)

    CORS(
        app,
        resources={
            r"/*": {
                "origins": [
                    "http://localhost:4000",
                    "http://127.0.0.1:4000"
                ]
            }
        }
    )

    @app.get("/")
    def home():
        return {
            "message": "Secure Tasks API",
            "status": "ok"
        }, 200

    return app


app = create_app()
api = Api(app)


from models import Task, TokenBlocklist, User

from auth_routes import (
    CurrentUserResource,
    LoginResource,
    LogoutResource,
    RefreshResource,
    RegisterResource
)

api.add_resource(
    RegisterResource,
    "/auth/register"
)

api.add_resource(
    LoginResource,
    "/auth/login"
)

api.add_resource(
    RefreshResource,
    "/auth/refresh"
)

api.add_resource(
    CurrentUserResource,
    "/auth/me"
)

api.add_resource(
    LogoutResource,
    "/auth/logout"
)


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5555,
        debug=True
    )