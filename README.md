# Task Flow API

A task management REST API built with Python and FastAPI. It supports creating, viewing, updating, deleting and filtering tasks, with SQLite for persistent storage.

This project started with JSON-file storage and was later extended to use SQLite as part of my backend development assignments with FlyRank.

## Tech Stack

- **Language:** Python 3.12+
- **Framework:** FastAPI
- **Database:** SQLite
- **Validation:** Pydantic
- **API Documentation:** Swagger UI
- **Package Management:** uv

## Getting Started

### Prerequisites

- Python 3.12 or later
- [uv](https://docs.astral.sh/uv/)

### Installation

Clone the repository:

```bash
git clone https://github.com/dahmeezy/Task-Flow-API.git
cd Task-Flow-API
```

Install the project dependencies:

```bash
uv sync
```

Start the development server:

```bash
uv run fastapi dev main.py
```

The API will be available at:

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns API information |
| GET | `/health` | Checks server status |
| GET | `/tasks` | Retrieves all tasks |
| GET | `/tasks/{id}` | Retrieves a specific task |
| POST | `/tasks` | Creates a task |
| PUT | `/tasks/{id}` | Updates a task |
| DELETE | `/tasks/{id}` | Deletes a task |
| GET | `/stats` | Returns task statistics |
| POST | `/reset` | Restores the sample tasks |

### Filtering Tasks

The GET `/tasks` endpoint supports filtering by completion status and title.

Examples:

```http
GET /tasks?done=true
GET /tasks?search=exercise
GET /tasks?done=false&search=read
```

### Example Request

Create a task:

```json
{
  "title": "Learn FastAPI"
}
```

Example task response:

```json
{
  "id": 4,
  "title": "Learn FastAPI",
  "done": false
}
```

## Database

Tasks are stored in a local SQLite database called `tasks.db`.

When the application starts, it:

1. Creates the `tasks` table if it does not already exist.
2. Inserts sample tasks if the table is empty.

The database stores each task's ID, title, completion status, creation timestamp and last updated timestamp.

SQLite was a practical choice for this project because it provides persistent storage without requiring a separate database server.

## What I Learned

- Building REST API endpoints with FastAPI.
- Implementing CRUD operations.
- Connecting a Python application to SQLite.
- Using SQL queries to retrieve, insert, update and delete records.
- Validating request data with Pydantic.
- Handling errors and HTTP status codes.
- Using Swagger UI to explore and test API endpoints.
- Moving from JSON-file storage to a relational database.

## Current Limitations

This is a learning project. It does not currently include authentication or role-based access control. The reset endpoint is intended for development and demonstration, not production use.

## Author

[Zainab Yusuf](https://github.com/dahmeezy)
