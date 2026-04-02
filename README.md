# Travel Planner API

A RESTful API for managing travel projects and places sourced from the [Art Institute of Chicago](https://api.artic.edu/docs/).

---

## Table of Contents

- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup](#setup)
  - [Option A — Local (Python)](#option-a--local-python)
  - [Option B — Docker](#option-b--docker)
- [Environment Variables](#environment-variables)
- [API Documentation](#api-documentation)
- [Endpoints](#endpoints)
- [Example Requests](#example-requests)
- [Business Rules](#business-rules)

---

## Tech Stack

| Layer | Choice |
|---|---|
| Framework | [FastAPI](https://fastapi.tiangolo.com/) |
| Database | SQLite via [SQLAlchemy](https://www.sqlalchemy.org/) |
| Validation | [Pydantic v2](https://docs.pydantic.dev/) |
| HTTP client | [httpx](https://www.python-httpx.org/) (Art Institute API calls) |
| Server | [Uvicorn](https://www.uvicorn.org/) |

---

## Project Structure

```
travel-planner/
├── app/
│   ├── main.py                  # FastAPI app entry point
│   ├── config.py                # Constants and env-var bindings
│   ├── database.py              # SQLAlchemy engine, session, Base
│   ├── auth.py                  # HTTP Basic Auth dependency
│   ├── models/
│   │   ├── project.py           # Project ORM model + ProjectStatus enum
│   │   └── place.py             # Place ORM model
│   ├── schemas/
│   │   ├── project.py           # Pydantic request / response schemas
│   │   ├── place.py
│   │   └── pagination.py        # Generic Page[T] schema
│   ├── routers/
│   │   ├── projects.py          # /projects routes
│   │   └── places.py            # /projects/{id}/places routes
│   ├── services/
│   │   ├── project_service.py   # Project business logic
│   │   └── place_service.py     # Place business logic
│   └── external/
│       └── artic_client.py      # Art Institute of Chicago API client (with cache)
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── postman_collection.json      # ← importable Postman collection
└── requirements.txt
```

---

## Setup

### Option A — Local (Python)

**Requirements:** Python 3.11+

```bash
# 1. Clone / navigate to the project
cd travel-planner

# 2. Create and activate a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. configure environment variables
cp .env.example .env
# Edit .env to change credentials or database path

# 5. Start the server
uvicorn app.main:app --reload --port 8000
```

The database file (`travel_planner.db`) is created automatically on first run.

---

### Option B — Docker

**Requirements:** Docker + Docker Compose

```bash
# Build and start
docker compose up --build

# Run in the background
docker compose up --build -d

# Stop
docker compose down

# Stop and delete the database volume
docker compose down -v
```

The SQLite database is stored in a named Docker volume (`sqlite_data`) so it persists across container restarts.

---

## Environment Variables

Copy `.env.example` to `.env` and edit as needed. All variables have defaults so the app works out of the box without a `.env` file.

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./travel_planner.db` | SQLAlchemy database URL |
| `AUTH_USERNAME` | `admin` | HTTP Basic Auth username |
| `AUTH_PASSWORD` | `secret` | HTTP Basic Auth password |

> **Note:** Docker Compose reads `.env` automatically. For local runs, either export the variables or set them in your shell before starting uvicorn.

---

## API Documentation

### Interactive (Swagger UI)

Start the server, then open:

```
http://localhost:8000/docs
```

Click **Authorize** (top right), enter your credentials (`admin` / `secret` by default), then use **Try it out** on any endpoint.

An alternative read-only view is available at:

```
http://localhost:8000/redoc
```

### Postman Collection

A complete Postman collection is included at [`postman_collection.json`](postman_collection.json).

**Import steps:**
1. Open Postman
2. **File → Import** → select `postman_collection.json`
3. The collection variables (`base_url`, `username`, `password`) are pre-configured
4. Open the **Auth** folder and run "Health check" to verify connectivity
5. Run **"Create project (with places)"** first — its test script captures `project_id` automatically
6. Run **"Add place to project"** next — its test script captures `place_id`
7. All subsequent requests use those captured variables

To run the full suite in sequence: click the **▶** next to the collection name → **Run collection**.

The collection includes 20 requests across three folders (Projects, Places, Auth) with Postman test scripts on every request that assert status codes and response shape.

---

## Endpoints

All endpoints except `GET /health` require **HTTP Basic Auth**.

### Projects

| Method | Path | Description |
|---|---|---|
| `POST` | `/projects` | Create a project (places optional in body) |
| `GET` | `/projects` | List projects — paginated, filterable by `status` |
| `GET` | `/projects/{id}` | Get a single project with its places |
| `PATCH` | `/projects/{id}` | Update name, description, or start date |
| `DELETE` | `/projects/{id}` | Delete a project (blocked if any place is visited) |

### Places

| Method | Path | Description |
|---|---|---|
| `POST` | `/projects/{id}/places` | Add a place (validated against Art Institute API) |
| `GET` | `/projects/{id}/places` | List places — paginated, filterable by `visited` |
| `GET` | `/projects/{id}/places/{pid}` | Get a single place |
| `PATCH` | `/projects/{id}/places/{pid}` | Update notes and/or mark as visited |

### Other

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health check — no auth required |
| `GET` | `/docs` | Swagger UI |
| `GET` | `/redoc` | ReDoc |

### Query parameters for list endpoints

**`GET /projects`**

| Param | Type | Default | Description |
|---|---|---|---|
| `page` | int ≥ 1 | `1` | Page number |
| `size` | int 1–100 | `20` | Items per page |
| `status` | `active` \| `completed` | — | Filter by project status |

**`GET /projects/{id}/places`**

| Param | Type | Default | Description |
|---|---|---|---|
| `page` | int ≥ 1 | `1` | Page number |
| `size` | int 1–100 | `20` | Items per page |
| `visited` | `true` \| `false` | — | Filter by visited status |

### Paginated response shape

```json
{
  "items": [...],
  "total": 42,
  "page": 1,
  "size": 20,
  "pages": 3
}
```

---

## Example Requests

Replace `admin:secret` with your configured credentials if changed.

### Create a project with places

```bash
curl -u admin:secret -X POST http://localhost:8000/projects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Chicago Art Trip",
    "description": "Must-see artworks",
    "start_date": "2026-06-15",
    "places": [
      { "external_id": 27992 },
      { "external_id": 14598 }
    ]
  }'
```

Place `external_id` values are artwork IDs from the Art Institute of Chicago API. You can discover them at `https://api.artic.edu/api/v1/artworks/search?q=monet`.

### List projects (filtered, paginated)

```bash
curl -u admin:secret "http://localhost:8000/projects?status=active&page=1&size=10"
```

### Add a place to an existing project

```bash
curl -u admin:secret -X POST http://localhost:8000/projects/1/places \
  -H "Content-Type: application/json" \
  -d '{ "external_id": 80607 }'
```

### Add notes to a place

```bash
curl -u admin:secret -X PATCH http://localhost:8000/projects/1/places/1 \
  -H "Content-Type: application/json" \
  -d '{ "notes": "Stunning use of light and shadow." }'
```

### Mark a place as visited

```bash
curl -u admin:secret -X PATCH http://localhost:8000/projects/1/places/1 \
  -H "Content-Type: application/json" \
  -d '{ "visited": true }'
```

When **all** places in a project are marked visited, the project status automatically changes to `completed`.

### List unvisited places

```bash
curl -u admin:secret "http://localhost:8000/projects/1/places?visited=false"
```

### Update project details

```bash
curl -u admin:secret -X PATCH http://localhost:8000/projects/1 \
  -H "Content-Type: application/json" \
  -d '{ "name": "Updated Trip Name", "start_date": "2026-07-01" }'
```

### Delete a project

```bash
curl -u admin:secret -X DELETE http://localhost:8000/projects/1
```

Returns `204 No Content` on success. Returns `400` if any place in the project has been visited.

---

## Business Rules

| Rule | Detail |
|---|---|
| Places per project | Minimum 0 at creation, maximum 10 at any time |
| Duplicate places | The same `external_id` cannot appear more than once in the same project |
| External validation | Every `external_id` is validated against the Art Institute of Chicago API before being stored |
| Auto-completion | A project's status changes to `completed` automatically when all its places are marked visited |
| Delete guard | A project cannot be deleted if one or more of its places have `visited: true` |
| Auth | All endpoints except `/health` require HTTP Basic Auth |
| Caching | Art Institute API responses are cached in memory for 5 minutes to avoid redundant external calls |
