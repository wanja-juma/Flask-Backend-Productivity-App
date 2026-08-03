# Secure Tasks Productivity Application

## Description

Secure Tasks Productivity Application is a full-stack productivity tool that allows users to create accounts and privately manage personal tasks.

The backend is built with Flask and provides JWT authentication, password hashing, database migrations, pagination and protected CRUD endpoints.

Each task belongs to a specific user. Authentication and authorization controls ensure that users can only view, create, update and delete their own tasks.

### Main features

- User registration
- Secure password hashing with Flask-Bcrypt
- Login using JWT authentication
- Access and refresh tokens
- JWT revocation during logout
- User-owned tasks
- Task creation, retrieval, updating and deletion
- Paginated task results
- Protected API endpoints
- Ownership-based authorization
- Database migrations with Flask-Migrate
- Database seeding
- Automated backend tests
- React frontend integration

## Technologies

### Backend

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- Flask-Bcrypt
- Flask-JWT-Extended
- Flask-RESTful
- Flask-CORS
- SQLite
- Pytest

### Frontend

- React
- Create React App
- JavaScript
- CSS

## Project structure

```text
tasks-project/
├── client-with-jwt/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── package-lock.json
│
├── server/
│   ├── app.py
│   ├── auth_routes.py
│   ├── config.py
│   ├── extensions.py
│   ├── models.py
│   ├── task_routes.py
│   ├── seed.py
│   ├── migrations/
│   ├── instance/
│   ├── tests/
│   │   ├── conftest.py
│   │   └── test_api.py
│   └── requirements.txt
│
├── .gitignore
├── Pipfile
├── Pipfile.lock
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone git@github.com:wanja-juma/Flask-Backend-Productivity-App.git
```

Move into the project:

```bash
cd tasks-project
```

### 2. Install backend dependencies

If the `Pipfile` is in the project root, run:

```bash
pipenv install
pipenv shell
```

If the `Pipfile` is inside the `server` directory, run:

```bash
cd server
pipenv install
pipenv shell
```

The required backend packages include:

```bash
pipenv install flask flask-sqlalchemy flask-migrate flask-bcrypt flask-jwt-extended flask-restful flask-cors python-dotenv
```

Install Pytest as a development dependency:

```bash
pipenv install pytest --dev
```

### 3. Configure environment variables

Create a `.env` file inside the `server` directory:

```env
FLASK_APP=app.py
FLASK_DEBUG=1
DATABASE_URL=sqlite:///tasks.db
JWT_SECRET_KEY=replace-this-with-a-secure-random-key
```

Generate a secure JWT secret with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated value into `JWT_SECRET_KEY`.

Do not commit `.env` to GitHub.

### 4. Create the database migrations

Move into the server directory:

```bash
cd server
```

Initialize the migrations directory:

```bash
python -m flask --app app db init
```

Only run `db init` if the `migrations` directory does not already exist.

Create a migration:

```bash
python -m flask --app app db migrate -m "create users tasks and token blocklist tables"
```

Apply the migration:

```bash
python -m flask --app app db upgrade
```

Check the current migration:

```bash
python -m flask --app app db current
```

### 5. Seed the database

From the `server` directory, run:

```bash
python seed.py
```

This creates sample development data in the database.

### 6. Install frontend dependencies

Open another terminal and move into the frontend directory:

```bash
cd client-with-jwt
```

Install the packages:

```bash
npm install
```

## Running the application

The backend and frontend should run in separate terminals.

### Run the Flask backend

From the `server` directory:

```bash
python app.py
```

Alternatively, run:

```bash
python -m flask --app app run --port 5555 --debug
```

The backend will be available at:

```text
http://127.0.0.1:5555
```

### Run the React frontend

From the `client-with-jwt` directory:

```bash
npm start
```

The frontend will be available at:

```text
http://localhost:4000
```

## Authentication

Protected endpoints require a valid access token.

After logging in, include the access token in the request header:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Example:

```bash
curl http://127.0.0.1:5555/tasks \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## API endpoints

### General endpoint

#### `GET /`

Checks whether the API is running.

Authentication required: No

Example response:

```json
{
  "message": "Secure Tasks API",
  "status": "ok"
}
```

---

## Authentication endpoints

### `POST /auth/register`

Registers a new user.

Authentication required: No

Request body:

```json
{
  "username": "wanja",
  "email": "wanja@example.com",
  "password": "Password123!"
}
```

Example successful response:

```json
{
  "message": "Registration successful.",
  "user": {
    "id": 1,
    "username": "wanja",
    "email": "wanja@example.com",
    "created_at": "2026-08-03T10:00:00"
  }
}
```

Successful status:

```text
201 Created
```

Possible errors:

- `400 Bad Request` — invalid registration information
- `409 Conflict` — username or email is already registered

---

### `POST /auth/login`

Authenticates a user and returns access and refresh tokens.

Authentication required: No

Request body:

```json
{
  "email": "wanja@example.com",
  "password": "Password123!"
}
```

Example successful response:

```json
{
  "access_token": "ACCESS_TOKEN",
  "refresh_token": "REFRESH_TOKEN",
  "user": {
    "id": 1,
    "username": "wanja",
    "email": "wanja@example.com",
    "created_at": "2026-08-03T10:00:00"
  }
}
```

Successful status:

```text
200 OK
```

Possible error:

- `401 Unauthorized` — invalid login credentials

---

### `POST /auth/refresh`

Generates a new access token using a valid refresh token.

Authentication required: Yes, using a refresh token

Required header:

```text
Authorization: Bearer YOUR_REFRESH_TOKEN
```

Example successful response:

```json
{
  "access_token": "NEW_ACCESS_TOKEN"
}
```

Successful status:

```text
200 OK
```

---

### `GET /auth/me`

Returns information about the currently authenticated user.

Authentication required: Yes

Required header:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Example successful response:

```json
{
  "user": {
    "id": 1,
    "username": "wanja",
    "email": "wanja@example.com",
    "created_at": "2026-08-03T10:00:00"
  }
}
```

Successful status:

```text
200 OK
```

---

### `DELETE /auth/logout`

Logs out the user by revoking the supplied access or refresh token.

Authentication required: Yes

Required header:

```text
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Example successful response:

```json
{
  "message": "Access token revoked."
}
```

Successful status:

```text
200 OK
```

After logout, the revoked token cannot be used to access protected endpoints.

---

## Task endpoints

All task endpoints require a valid JWT access token.

Users can only access tasks belonging to their own accounts.

### `GET /tasks`

Returns a paginated collection of tasks belonging to the authenticated user.

Authentication required: Yes

Query parameters:

| Parameter | Description | Default |
|---|---|---:|
| `page` | Page number to retrieve | `1` |
| `per_page` | Number of tasks per page | `10` |

The maximum value allowed for `per_page` is `100`.

Example request:

```text
GET /tasks?page=1&per_page=10
```

Example successful response:

```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Complete the backend",
      "description": "Finish the Flask API",
      "completed": false,
      "created_at": "2026-08-03T10:00:00",
      "updated_at": "2026-08-03T10:00:00"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 10,
    "total_items": 1,
    "total_pages": 1,
    "has_next": false,
    "has_previous": false
  }
}
```

Successful status:

```text
200 OK
```

---

### `POST /tasks`

Creates a new task for the authenticated user.

Authentication required: Yes

Request body:

```json
{
  "title": "Connect the frontend",
  "description": "Connect React to the Flask API",
  "completed": false
}
```

The server obtains the task owner from the JWT. A client cannot assign the task to another user.

Example successful response:

```json
{
  "task": {
    "id": 1,
    "title": "Connect the frontend",
    "description": "Connect React to the Flask API",
    "completed": false,
    "created_at": "2026-08-03T10:00:00",
    "updated_at": "2026-08-03T10:00:00"
  }
}
```

Successful status:

```text
201 Created
```

Possible error:

- `400 Bad Request` — missing or invalid task information

---

### `GET /tasks/<task_id>`

Returns a single task belonging to the authenticated user.

Authentication required: Yes

Example:

```text
GET /tasks/1
```

Example successful response:

```json
{
  "task": {
    "id": 1,
    "title": "Connect the frontend",
    "description": "Connect React to the Flask API",
    "completed": false,
    "created_at": "2026-08-03T10:00:00",
    "updated_at": "2026-08-03T10:00:00"
  }
}
```

Successful status:

```text
200 OK
```

Possible error:

- `404 Not Found` — the task does not exist or belongs to another user

---

### `PATCH /tasks/<task_id>`

Updates one or more fields on a task belonging to the authenticated user.

Authentication required: Yes

Editable fields:

- `title`
- `description`
- `completed`

Example:

```text
PATCH /tasks/1
```

Request body:

```json
{
  "title": "Connect and test the frontend",
  "completed": true
}
```

Example successful response:

```json
{
  "task": {
    "id": 1,
    "title": "Connect and test the frontend",
    "description": "Connect React to the Flask API",
    "completed": true,
    "created_at": "2026-08-03T10:00:00",
    "updated_at": "2026-08-03T11:00:00"
  }
}
```

Successful status:

```text
200 OK
```

Possible errors:

- `400 Bad Request` — no valid fields were provided
- `404 Not Found` — the task does not exist or belongs to another user

---

### `DELETE /tasks/<task_id>`

Deletes a task belonging to the authenticated user.

Authentication required: Yes

Example:

```text
DELETE /tasks/1
```

Successful status:

```text
204 No Content
```

Possible error:

- `404 Not Found` — the task does not exist or belongs to another user

## Authorization and security

The application protects user information using the following measures:

- Passwords are hashed with Flask-Bcrypt.
- Plain-text passwords are never stored in the database.
- Protected endpoints require valid JWT access tokens.
- Task ownership is obtained from the authenticated JWT identity.
- Clients cannot assign tasks to other users.
- Task queries filter by both the task ID and authenticated user ID.
- Users receive `404 Not Found` when attempting to access another user’s task.
- Logged-out tokens are stored in a token blocklist.
- JWT secrets are loaded from environment variables.
- CORS access is restricted to the React frontend.

## Running tests

Move into the server directory:

```bash
cd server
```

Run the test suite:

```bash
python -m pytest -q
```

The tests cover:

- User registration
- Password hashing
- Duplicate-user prevention
- Login
- Invalid login handling
- Access token generation
- Refresh token generation
- Logout and token revocation
- Protected endpoints
- Task creation
- Task retrieval
- Task updates
- Task deletion
- Pagination
- User ownership and authorization

## Database migration commands

Create a new migration after changing a model:

```bash
python -m flask --app app db migrate -m "describe the model change"
```

Apply pending migrations:

```bash
python -m flask --app app db upgrade
```

View the current migration:

```bash
python -m flask --app app db current
```

View migration history:

```bash
python -m flask --app app db history
```

Downgrade one migration if necessary:

```bash
python -m flask --app app db downgrade
```
