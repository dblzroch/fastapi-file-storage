"""User routes: list, get, update quota."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from filestore.database import get_db
from filestore.models import User
from filestore.schemas import Message, UserRead

router = APIRouter()


@router.get("", response_model=list[UserRead])
async def list_users(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
) -> list[UserRead]:
    """List all users."""
    result = await db.execute(select(User).offset(skip).limit(limit))
    return result.scalars().all()  # type: ignore[return-value]


@router.get("/{user_id}", response_model=UserRead)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)) -> UserRead:
    """Get a user by ID."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/{user_id}/quota", response_model=UserRead)
async def update_quota(
    user_id: int,
    quota_mb: int = Query(..., gt=0),
    db: AsyncSession = Depends(get_db),
) -> UserRead:
    """Update a user's storage quota."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.quota_mb = quota_mb
    await db.commit()
    await db.refresh(user)
    return user


@router.delete("/{user_id}", response_model=Message)
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)) -> Message:
    """Delete a user."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    await db.delete(user)
    await db.commit()
    return Message(detail="User deleted successfully")
