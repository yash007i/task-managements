# 🧪 Task Management REST API

A fully async RESTful API built with FastAPI, PostgreSQL, JWT Authentication, and SQLAlchemy 2.0.

---

## 🛠 Tech Stack

- Python 3.10+
- FastAPI
- SQLAlchemy 2.0 (async)
- asyncpg
- PostgreSQL
- JWT (python-jose)
- Passlib + bcrypt
- Alembic (migrations)
- pytest + httpx (testing)

---

## 📁 Project Structure
```
task_manager/
├── src/
│   ├── main.py              # FastAPI app entry point
│   ├── database.py          # DB connection setup
│   ├── dependencies.py      # JWT token validation
│   ├── utils.py             # JWT token creation
│   ├── models/
│   │   ├── user.py          # User DB model
│   │   └── task.py          # Task DB model
│   ├── schemas/
│   │   ├── user.py          # User Pydantic schemas
│   │   ├── task.py          # Task Pydantic schemas
│   │   └── token.py         # Token Pydantic schema
│   ├── routers/
│   │   ├── auth.py          # Auth endpoints
│   │   └── tasks.py         # Task endpoints
│   └── services/
│       ├── auth_service.py  # Auth business logic
│       └── task_service.py  # Task business logic
├── tests/
│   ├── test_auth.py         # Auth tests
│   └── test_tasks.py        # Task tests
├── alembic/                 # Migration files
├── .env                     # Environment variables (never commit!)
├── .env.example             # Safe template
├── pytest.ini               # Pytest config
├── conftest.py              # Test fixtures
└── requirements.txt
```

---

## ⚙️ Local Setup

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/task-management.git
cd task-management
```

### 2. Create and activate virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and fill in your values:
```bash
copy .env.example .env      # Windows
cp .env.example .env        # Mac/Linux
```

Open `.env` and update:
```env
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/task_manager_db
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 5. Create PostgreSQL database
```sql
CREATE DATABASE task_manager_db;
```

---

## 🗄️ Database Migrations

We use **Alembic** to manage database schema changes.

### Run existing migrations (create tables)
```bash
alembic upgrade head
```

### Create a new migration after model changes
```bash
alembic revision --autogenerate -m "describe your change here"
```

### Apply the new migration
```bash
alembic upgrade head
```

### Rollback last migration
```bash
alembic downgrade -1
```

### Rollback all migrations
```bash
alembic downgrade base
```

### View migration history
```bash
alembic history
```

### View current migration version
```bash
alembic current
```

---

## 🚀 Running the Server

### Development (with auto-reload)
```bash
uvicorn src.main:app --reload
```

### Production
```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

Server runs at: `http://127.0.0.1:8000`

---

## 📖 API Documentation

Once the server is running, open:

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

---

## 🔐 API Endpoints

### Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/auth/register` | Register new user | No |
| POST | `/auth/login` | Login and get JWT token | No |
| GET | `/auth/me` | Get current user profile | Yes |

### Tasks

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/tasks/` | Create a new task | Yes |
| GET | `/tasks/` | Get all your tasks | Yes |
| GET | `/tasks/{id}` | Get a specific task | Yes |
| PUT | `/tasks/{id}` | Update a task | Yes |
| DELETE | `/tasks/{id}` | Delete a task | Yes |

### Task Filters (GET /tasks/)

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `status` | string | Filter by status | `todo`, `in-progress`, `done` |
| `priority` | string | Filter by priority | `low`, `medium`, `high` |
| `search` | string | Search by title | `meeting` |
| `page` | int | Page number | `1` |
| `page_size` | int | Items per page | `10` |

---

## 🧪 Running Tests

### Run all tests
```bash
pytest tests/ -v
```

### Run with output printed
```bash
pytest tests/ -v -s
```

### Run only auth tests
```bash
pytest tests/test_auth.py -v
```

### Run only task tests
```bash
pytest tests/test_tasks.py -v
```

### Run a single test
```bash
pytest tests/test_auth.py::test_register_user -v
```

### Stop at first failure
```bash
pytest tests/ -v -x
```

---

## 🔒 Security Notes

- Passwords are hashed using **bcrypt** — never stored as plain text
- JWT tokens expire after 30 minutes
- Users can only access their **own tasks**
- Sensitive data like `hashed_password` is **never** returned in responses
- Environment variables are stored in `.env` — **never commit this file**

---

## 📝 .env.example
```env
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/task_manager_db
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```