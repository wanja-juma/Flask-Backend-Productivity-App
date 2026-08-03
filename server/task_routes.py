from flask import request
from flask_jwt_extended import (
    get_jwt_identity,
    jwt_required
)
from flask_restful import Resource

from extensions import db
from models import Task


def current_user_id():

    return int(get_jwt_identity())


def owned_task_or_404(task_id):
   
    return Task.query.filter_by(
        id=task_id,
        user_id=current_user_id()
    ).first()


def validate_task(data, partial=False):
    errors = {}

    if not partial or "title" in data:
        title = data.get("title")

        if not isinstance(title, str) or not title.strip():
            errors["title"] = "Title is required."

        elif len(title.strip()) > 150:
            errors["title"] = (
                "Title cannot exceed 150 characters."
            )

    if "description" in data:
        if not isinstance(data["description"], str):
            errors["description"] = (
                "Description must be a string."
            )

    if "completed" in data:
        if not isinstance(data["completed"], bool):
            errors["completed"] = (
                "Completed must be true or false."
            )

    return errors


class TaskListResource(Resource):

    @jwt_required()
    def get(self):
        page = request.args.get(
            "page",
            default=1,
            type=int
        )

        per_page = request.args.get(
            "per_page",
            default=10,
            type=int
        )

        if page is None or per_page is None:
            return {
                "error": "Pagination values must be integers."
            }, 400

        page = max(page, 1)

        # Allow between 1 and 100 tasks per page.
        per_page = min(max(per_page, 1), 100)

        pagination = (
            Task.query
            .filter_by(user_id=current_user_id())
            .order_by(
                Task.created_at.desc(),
                Task.id.desc()
            )
            .paginate(
                page=page,
                per_page=per_page,
                error_out=False
            )
        )

        return {
            "tasks": [
                task.to_dict()
                for task in pagination.items
            ],
            "pagination": {
                "page": pagination.page,
                "per_page": pagination.per_page,
                "total_items": pagination.total,
                "total_pages": pagination.pages,
                "has_next": pagination.has_next,
                "has_previous": pagination.has_prev
            }
        }, 200

    @jwt_required()
    def post(self):
        data = request.get_json(silent=True) or {}

        errors = validate_task(data)

        if errors:
            return {
                "errors": errors
            }, 400

        task = Task(
            title=data["title"].strip(),
            description=data.get(
                "description",
                ""
            ).strip(),
            completed=data.get(
                "completed",
                False
            ),
            # The user ID comes from the JWT, not request JSON.
            user_id=current_user_id()
        )

        db.session.add(task)
        db.session.commit()

        return {
            "task": task.to_dict()
        }, 201


class TaskResource(Resource):

    # Protect every method in this resource.
    method_decorators = [jwt_required()]

    def get(self, task_id):
        task = owned_task_or_404(task_id)

        if not task:
            return {
                "error": "Task not found."
            }, 404

        return {
            "task": task.to_dict()
        }, 200

    def patch(self, task_id):
        task = owned_task_or_404(task_id)

        if not task:
            return {
                "error": "Task not found."
            }, 404

        data = request.get_json(silent=True) or {}

        # Users may edit only these fields.
        allowed_fields = {
            "title",
            "description",
            "completed"
        }

        updates = {
            key: value
            for key, value in data.items()
            if key in allowed_fields
        }

        if not updates:
            return {
                "error": (
                    "Provide at least one editable task field."
                )
            }, 400

        errors = validate_task(
            updates,
            partial=True
        )

        if errors:
            return {
                "errors": errors
            }, 400

        if "title" in updates:
            task.title = updates["title"].strip()

        if "description" in updates:
            task.description = (
                updates["description"].strip()
            )

        if "completed" in updates:
            task.completed = updates["completed"]

        db.session.commit()

        return {
            "task": task.to_dict()
        }, 200

    def delete(self, task_id):
        task = owned_task_or_404(task_id)

        if not task:
            return {
                "error": "Task not found."
            }, 404

        db.session.delete(task)
        db.session.commit()

        return "", 204