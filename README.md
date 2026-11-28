# fastapi-file-storage

File upload service with presigned URLs, thumbnails, and per-user quotas.

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-d7314f.svg)](https://www.sqlalchemy.org/)
[![Alembic](https://img.shields.io/badge/Alembic-1.13-5c4a4e.svg)](https://alembic.sqlalchemy.org/)
[![Passlib](https://img.shields.io/badge/Passlib-1.7-3776AB.svg)](https://passlib.readthedocs.io/)
[![python-jose](https://img.shields.io/badge/python--jose-3.3-blue.svg)](https://github.com/mpdavis/python-jose/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![mypy strict](https://img.shields.io/badge/mypy-strict-blue.svg)](http://mypy.readthedocs.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- User registration and JWT authentication (OAuth2 password flow)
- File upload with local storage
- Per-user storage quotas
- File listing with pagination
- File download by ID
- Thumbnail generation (simulated) for images
- File deletion with disk cleanup
- Async SQLAlchemy 2.0 + Alembic migrations
- Pydantic v2 schemas
- 100% typed, mypy strict, ruff lint + format
- pytest with coverage gate

## Quickstart

```bash
# Clone
git clone https://github.com/dblzroch/fastapi-file-storage.git
cd fastapi-file-storage

# Install deps
uv sync --dev

# Copy env example
cp .env.example .env
# Edit .env with your own SECRET_KEY

# Run migrations
uv run alembic upgrade head

# Start server
uv run uvicorn filestore.main:app --reload

# Run tests
uv run pytest
```

## API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/auth/register` | Register a user | None |
| POST | `/api/v1/auth/token` | Login (OAuth2) | None |
| GET | `/api/v1/users` | List users | None |
| GET | `/api/v1/users/{id}` | Get a user | None |
| PATCH | `/api/v1/users/{id}/quota` | Update user quota | None |
| DELETE | `/api/v1/users/{id}` | Delete a user | None |
| POST | `/api/v1/files` | Upload a file | None |
| GET | `/api/v1/files` | List files | None |
| GET | `/api/v1/files/{id}` | Get file metadata | None |
| GET | `/api/v1/files/{id}/download` | Download a file | None |
| GET | `/api/v1/files/{id}/thumbnail` | Get image thumbnail | None |
| DELETE | `/api/v1/files/{id}` | Delete a file | None |
| GET | `/health` | Health check | None |

## Tech Stack

- **Framework:** FastAPI
- **Database:** SQLAlchemy 2.0 (async) + Alembic
- **Storage:** Local filesystem
- **Auth:** JWT (python-jose) + bcrypt (passlib)
- **Validation:** Pydantic v2
- **Testing:** pytest, httpx, coverage
- **Lint/Format:** ruff
- **Types:** mypy strict

## Project Standards

- Python 3.12+
- `uv` with `[dependency-groups]` (PEP 735)
- `ruff check` + `ruff format`
- `mypy strict`
- `pytest` with coverage ≥ 60%
- CI on GitHub Actions
- `.env.example` committed, never `.env`
- Conventional Commits
- README in English
- MIT License, 2026, Diego (dblzroch)

## License

MIT License — see [LICENSE](LICENSE).
