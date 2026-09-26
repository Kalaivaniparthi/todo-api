# Task API

A production-grade CRUD API built with **FastAPI**, **PostgreSQL**, and **Docker Compose**.

This project demonstrates the **repository pattern**: the API layer and the storage layer are decoupled, so swapping databases does not require changing any routes.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Language | Python 3.11 |
| Framework | FastAPI |
| Database | PostgreSQL 15 |
| Containerization | Docker + Docker Compose |
| Driver | psycopg2 (raw SQL) |
| Config | python-dotenv |

---

## Architecture: Why This Matters

The most important lesson in this assignment is that **switching storage changed only one file**.

### Before (A2)

```
Client → FastAPI Routes → SQLite (in main.py)
```

### After (A3)

```
Client → FastAPI Routes → db.py (repository) → PostgreSQL (Docker)
```

**The routes in `main.py` did NOT change.** Only the storage logic moved to `db.py`.

This is the **repository pattern**:
- `main.py` describes *what* the API does.
- `db.py` describes *where* the data lives.

To switch from PostgreSQL to MySQL, or MongoDB, you only rewrite `db.py`. The routes stay the same. That is the payoff of good layering.

---

## Project Structure

```
todo-api/
├── main.py               # FastAPI routes (storage-agnostic)
├── db.py                 # PostgreSQL repository (all SQL lives here)
├── init.sql              # Table schema + seed data (runs on first boot)
├── Dockerfile            # Builds the FastAPI app image
├── docker-compose.yml    # Orchestrates app + database together
├── requirements.txt      # Python dependencies
├── .env.example          # Template for environment variables (committed)
├── .env                  # Real secrets (GITIGNORED)
├── .gitignore            # Keeps secrets out of Git
└── README.md             # This file
```

---

## Why PostgreSQL + Docker?

### Why PostgreSQL?
- Production-grade relational database
- Handles concurrent connections (unlike SQLite)
- Supports advanced indexing, JSON, and full-text search — critical for AI workloads later
- Industry standard for backend services

### Why Docker?
- Reproducible environment: what runs on my laptop runs on yours
- `docker compose up` starts the **entire stack** with one command
- Volumes ensure data survives container restarts
- No need to install PostgreSQL on your machine — it runs in a container

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Kalaivaniparthi/todo-api.git
cd todo-api
```

### 2. Create your `.env` file

```bash
cp .env.example .env
```

Edit `.env` if you want different credentials:

```
DATABASE_URL=postgresql://user:password@db:5432/tasks_db
POSTGRES_USER=user
POSTGRES_PASSWORD=password
POSTGRES_DB=tasks_db
```

### 3. Start the full stack

```bash
docker compose up --build
```

### 4. Access the API

| URL | Description |
|-----|-------------|
| http://localhost:8000/ | API info |
| http://localhost:8000/tasks | List all tasks |
| http://localhost:8000/docs | Swagger UI (interactive) |
| http://localhost:8000/health | Health check |

---

## Persistence Proof

This is the money shot — the reason we containerized the stack.

I proved that **data survives a full container restart** with this exact procedure:

1. **Created a task:**

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Persistence proof"}'
```

Response: `{"id":4,"title":"Persistence proof","done":0}`

2. **Confirmed it existed:**

```bash
curl http://localhost:8000/tasks
```

Returned 4 tasks, including `id=4`.

3. **Stopped and destroyed the containers:**

```bash
docker compose down
```

Notice: **no `-v` flag** — the volume is preserved.

4. **Restarted the stack:**

```bash
docker compose up
```

This time there was **no `CREATE TABLE`** and **no `INSERT 0 3`** — proving the data directory was intact.

5. **Checked again:**

```bash
curl http://localhost:8000/tasks
```

**All 4 tasks were still there, including "Persistence proof".**

### Why it works

The `docker-compose.yml` declares a named volume:

```yaml
volumes:
  postgres_data:
```

This volume is mounted into Postgres at `/var/lib/postgresql/data`. When the container is destroyed, the volume remains. On restart, Postgres reattaches to the same volume.

---

## API Endpoints

| Method | Endpoint | Description | Success | Errors |
|--------|----------|-------------|---------|--------|
| GET | / | API info | 200 | — |
| GET | /health | Health check | 200 | — |
| GET | /tasks | List all tasks | 200 | — |
| GET | /tasks/{id} | Get one task | 200 | 404 |
| POST | /tasks | Create a task | 201 | 400 |
| PUT | /tasks/{id} | Update a task | 200 | 400, 404 |
| DELETE | /tasks/{id} | Delete a task | 204 | 404 |

---

## Example Usage

```bash
# List all tasks
curl http://localhost:8000/tasks

# Create a task
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Buy milk"}'

# Get one task
curl http://localhost:8000/tasks/4

# Update a task
curl -X PUT http://localhost:8000/tasks/4 \
  -H "Content-Type: application/json" \
  -d '{"done":true}'

# Delete a task
curl -X DELETE http://localhost:8000/tasks/4
```

---

## Database Schema

The table is created automatically on first container startup by `init.sql`:

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0
);
```

Three example tasks are seeded only if the table is empty.

---

## Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| DATABASE_URL | Full connection string | postgresql://user:password@db:5432/tasks_db |
| POSTGRES_USER | Database user | user |
| POSTGRES_PASSWORD | Database password | password |
| POSTGRES_DB | Database name | tasks_db |

**Never commit `.env`.** The template `.env.example` is committed instead.

---

## Useful Docker Commands

| Command | What it does |
|---------|--------------|
| docker compose up --build | Build images and start the stack |
| docker compose up -d | Start in background (detached) |
| docker compose down | Stop and remove containers (volume preserved) |
| docker compose down -v | Stop and remove containers AND volume (deletes data!) |
| docker compose logs -f | Follow logs from all services |
| docker compose ps | Show running containers |
| docker ps | Show all running containers |

---

## Screenshots


<img width="640" height="251" alt="Screenshot 2026-09-26 215040" src="https://github.com/user-attachments/assets/f07f3fbd-12e6-4532-888e-594e9706ec6a" />


### Persistence Proof

<img width="578" height="287" alt="Screenshot 2026-09-26 215505" src="https://github.com/user-attachments/assets/1d2dc2b2-8d1a-4553-b3c8-1a8125695308" />


### Swagger UI
<img width="638" height="295" alt="Screenshot 2026-09-26 215552" src="https://github.com/user-attachments/assets/5667a6e8-c760-4441-ac05-f20d32e9e901" />


---

## What I Learned

- **Docker** packages an app and its dependencies into a portable container.
- **Docker Compose** orchestrates multiple services (app + DB) with one command.
- **Volumes** persist data beyond the container lifecycle.
- **.env** keeps secrets out of version control.
- **Repository pattern** lets you swap the storage backend without touching the API routes.
- **init.sql** auto-runs on first Postgres boot, so the schema is versioned with the code.

---

## License

Created as part of the **FlyRank AI Backend Engineering Internship** — Week 3, Assignment A3.

---

## Author

**Kalaivani Parthi**

- GitHub: [@Kalaivaniparthi](https://github.com/Kalaivaniparthi)
- Project: [todo-api](https://github.com/Kalaivaniparthi/todo-api)
