from app import app
from extensions import db
from models import Task, TokenBlocklist, User


with app.app_context():
    print("Deleting existing data...")

    TokenBlocklist.query.delete()
    Task.query.delete()
    User.query.delete()

    demo_user = User(
        username="demo",
        email="demo@example.com"
    )

    demo_user.set_password("Password123!")

    db.session.add(demo_user)
    db.session.flush()

    first_task = Task(
        title="Plan the week",
        description="Choose the top three priorities.",
        completed=False,
        user_id=demo_user.id
    )

    second_task = Task(
        title="Finish the API",
        description="Run tests and review documentation.",
        completed=False,
        user_id=demo_user.id
    )

    db.session.add_all([
        first_task,
        second_task
    ])

    db.session.commit()

    print("Database seeded successfully.")
    print("Email: demo@example.com")
    print("Password: Password123!")