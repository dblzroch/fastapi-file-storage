"""File routes: upload, list, get, presigned download, delete."""

import secrets
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from filestore.config import settings
from filestore.database import get_db
from filestore.models import File as FileModel
from filestore.models import User
from filestore.schemas import FileRead, Message

router = APIRouter()


@router.post("", response_model=FileRead, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> FileRead:
    """Upload a file and store it locally."""
    # For demo: associate with a default user (id=1) or create on the fly
    result = await db.execute(select(User).limit(1))
    owner = result.scalar_one_or_none()
    if not owner:
        owner = User(
            email="demo@example.com",
            username="demo",
            quota_mb=settings.DEFAULT_QUOTA_MB,
            hashed_password="",
        )
        db.add(owner)
        await db.commit()
        await db.refresh(owner)

    # Check quota
    file_size = 0
    content = await file.read()
    file_size = len(content)

    if owner.used_mb * 1024 * 1024 + file_size > owner.quota_mb * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Storage quota exceeded")

    # Generate unique filename
    ext = Path(file.filename or "upload").suffix
    stored_name = f"{secrets.token_urlsafe(16)}{ext}"
    storage_path = Path(settings.STORAGE_PATH) / stored_name

    is_image = (file.content_type or "").startswith("image/")
    thumbnail_path: str | None = None

    # Save file
    with open(storage_path, "wb") as f:
        f.write(content)

    # Simulate thumbnail for images
    if is_image:
        thumbnail_path = str(Path(settings.STORAGE_PATH) / f"thumb_{stored_name}")
        # In production, generate real thumbnail with Pillow
        Path(thumbnail_path).touch()

    # Update user quota
    owner.used_mb += file_size // (1024 * 1024) + 1

    file_record = FileModel(
        filename=stored_name,
        original_filename=file.filename or "upload",
        content_type=file.content_type or "application/octet-stream",
        size_bytes=file_size,
        storage_path=str(storage_path),
        thumbnail_path=thumbnail_path,
        is_image=is_image,
        owner_id=owner.id,
    )
    db.add(file_record)
    await db.commit()
    await db.refresh(file_record)

    return file_record


@router.get("", response_model=list[FileRead])
async def list_files(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
) -> list[FileRead]:
    """List all stored files."""
    result = await db.execute(select(FileModel).offset(skip).limit(limit))
    return result.scalars().all()  # type: ignore[return-value]


@router.get("/{file_id}", response_model=FileRead)
async def get_file(
    file_id: int, db: AsyncSession = Depends(get_db)
) -> FileRead:
    """Get file metadata by ID."""
    result = await db.execute(select(FileModel).where(FileModel.id == file_id))
    file_rec = result.scalar_one_or_none()
    if not file_rec:
        raise HTTPException(status_code=404, detail="File not found")
    return file_rec


@router.get("/{file_id}/download")
async def download_file(
    file_id: int, db: AsyncSession = Depends(get_db)
) -> FileResponse:
    """Download a file (presigned-style URL serves the stored file)."""
    result = await db.execute(select(FileModel).where(FileModel.id == file_id))
    file_rec = result.scalar_one_or_none()
    if not file_rec:
        raise HTTPException(status_code=404, detail="File not found")
    path = Path(file_rec.storage_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found on disk")
    return FileResponse(
        path=path,
        media_type=file_rec.content_type,
        filename=file_rec.original_filename,
    )


@router.get("/{file_id}/thumbnail")
async def get_thumbnail(
    file_id: int, db: AsyncSession = Depends(get_db)
) -> FileResponse:
    """Get the thumbnail of an image file."""
    result = await db.execute(select(FileModel).where(FileModel.id == file_id))
    file_rec = result.scalar_one_or_none()
    if not file_rec or not file_rec.is_image:
        raise HTTPException(status_code=404, detail="Thumbnail not found")
    if not file_rec.thumbnail_path:
        raise HTTPException(status_code=404, detail="Thumbnail not available")
    path = Path(file_rec.thumbnail_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Thumbnail not found on disk")
    return FileResponse(path=path, media_type="image/png")


@router.delete("/{file_id}", response_model=Message)
async def delete_file(
    file_id: int, db: AsyncSession = Depends(get_db)
) -> Message:
    """Delete a file."""
    result = await db.execute(select(FileModel).where(FileModel.id == file_id))
    file_rec = result.scalar_one_or_none()
    if not file_rec:
        raise HTTPException(status_code=404, detail="File not found")

    # Remove from disk if exists
    path = Path(file_rec.storage_path)
    if path.exists():
        path.unlink()
    if file_rec.thumbnail_path:
        thumb = Path(file_rec.thumbnail_path)
        if thumb.exists():
            thumb.unlink()

    await db.delete(file_rec)
    await db.commit()
    return Message(detail="File deleted successfully")
