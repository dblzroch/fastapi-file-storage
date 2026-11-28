"""Tests for fastapi-file-storage file storage service."""

from collections.abc import AsyncGenerator

import pytest
from filestore.main import app
from httpx import ASGITransport, AsyncClient


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async HTTP client for testing."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as ac:
        yield ac


# ------------------------------------------------------------------
# Health
# ------------------------------------------------------------------
@pytest.mark.asyncio
async def test_health(client: AsyncClient) -> None:
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


# ------------------------------------------------------------------
# Users
# ------------------------------------------------------------------
@pytest.mark.asyncio
async def test_register_user(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "user@example.com",
            "username": "testuser",
            "password": "secret123",
            "quota_mb": 100,
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["email"] == "user@example.com"
    assert data["username"] == "testuser"
    assert data["quota_mb"] == 100


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient) -> None:
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "dup@example.com",
            "username": "dupuser",
            "password": "secret123",
        },
    )
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "dup@example.com",
            "username": "dupuser2",
            "password": "secret123",
        },
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_list_users(client: AsyncClient) -> None:
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "a@example.com",
            "username": "usera",
            "password": "secret123",
        },
    )
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "b@example.com",
            "username": "userb",
            "password": "secret123",
        },
    )
    resp = await client.get("/api/v1/users")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


# ------------------------------------------------------------------
# Files
# ------------------------------------------------------------------
@pytest.mark.asyncio
async def test_upload_file(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/files",
        files={"file": ("test.txt", b"hello world", "text/plain")},
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["original_filename"] == "test.txt"
    assert data["content_type"] == "text/plain"
    assert data["size_bytes"] == 11


@pytest.mark.asyncio
async def test_list_files(client: AsyncClient) -> None:
    await client.post(
        "/api/v1/files",
        files={"file": ("a.txt", b"aaa", "text/plain")},
    )
    await client.post(
        "/api/v1/files",
        files={"file": ("b.txt", b"bbb", "text/plain")},
    )
    resp = await client.get("/api/v1/files")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


@pytest.mark.asyncio
async def test_get_file(client: AsyncClient) -> None:
    create_resp = await client.post(
        "/api/v1/files",
        files={"file": ("get.txt", b"content", "text/plain")},
    )
    file_id = create_resp.json()["id"]

    resp = await client.get(f"/api/v1/files/{file_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == file_id


@pytest.mark.asyncio
async def test_get_file_not_found(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/files/99999")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_download_file(client: AsyncClient) -> None:
    create_resp = await client.post(
        "/api/v1/files",
        files={"file": ("dl.txt", b"download me", "text/plain")},
    )
    file_id = create_resp.json()["id"]

    resp = await client.get(f"/api/v1/files/{file_id}/download")
    assert resp.status_code == 200
    assert resp.content == b"download me"


@pytest.mark.asyncio
async def test_delete_file(client: AsyncClient) -> None:
    create_resp = await client.post(
        "/api/v1/files",
        files={"file": ("del.txt", b"to delete", "text/plain")},
    )
    file_id = create_resp.json()["id"]

    resp = await client.delete(f"/api/v1/files/{file_id}")
    assert resp.status_code == 200

    resp = await client.get(f"/api/v1/files/{file_id}")
    assert resp.status_code == 404


# ------------------------------------------------------------------
# Quota
# ------------------------------------------------------------------
@pytest.mark.asyncio
async def test_update_quota(client: AsyncClient) -> None:
    user_resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "quota@example.com",
            "username": "quser",
            "password": "secret123",
            "quota_mb": 50,
        },
    )
    user_id = user_resp.json()["id"]

    resp = await client.patch(
        f"/api/v1/users/{user_id}/quota",
        params={"quota_mb": 200},
    )
    assert resp.status_code == 200
    assert resp.json()["quota_mb"] == 200
