"""Authentication and optional dietary profile service functions."""

from typing import Optional
import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User, UserDietaryProfile
from app.schemas.auth import DietaryProfileUpdate, LoginRequest, RegisterRequest


def _normalize_email(email: str) -> str:
    return email.strip().lower()


def register_user(db: Session, payload: RegisterRequest) -> tuple[User, str]:
    """Create a new user with hashed password and return (user, access_token)."""
    normalized_email = _normalize_email(payload.email)
    existing = db.scalar(select(User).where(User.email == normalized_email))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        name=payload.name.strip(),
        email=normalized_email,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.flush()

    profile = UserDietaryProfile(user_id=user.id)
    db.add(profile)
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=str(user.id))
    return user, token


def authenticate_user(db: Session, payload: LoginRequest) -> tuple[User, str]:
    """Verify credentials and return (user, access_token)."""
    normalized_email = _normalize_email(payload.email)
    user = db.scalar(select(User).where(User.email == normalized_email))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_access_token(subject=str(user.id))
    return user, token


def get_user_by_id(db: Session, user_id: str) -> Optional[User]:
    """Look up a user by UUID string; return None if invalid UUID or not found."""
    try:
        parsed_id = uuid.UUID(user_id)
    except ValueError:
        return None
    return db.scalar(select(User).where(User.id == parsed_id))


def update_dietary_profile(
    db: Session,
    user: User,
    payload: DietaryProfileUpdate,
) -> UserDietaryProfile:
    """Update optional dietary preferences and declared conditions for a user."""
    profile = user.dietary_profile
    if profile is None:
        profile = UserDietaryProfile(user_id=user.id)
        db.add(profile)

    updates = payload.model_dump(exclude_unset=True)
    for field_name, value in updates.items():
        if value is not None:
            setattr(profile, field_name, value)

    db.commit()
    db.refresh(profile)
    return profile
