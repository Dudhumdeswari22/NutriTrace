"""Authentication and user dietary profile endpoints."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import (
    AuthTokenResponse,
    DietaryProfileResponse,
    DietaryProfileUpdate,
    LoginRequest,
    RegisterRequest,
    UserResponse,
)
from app.services.auth_service import (
    authenticate_user,
    register_user,
    update_dietary_profile,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=AuthTokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    """Register a new user account and initialize an empty optional dietary profile."""
    user, token = register_user(db, payload)
    return AuthTokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user),
    )


@router.post("/login", response_model=AuthTokenResponse)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    """Authenticate with email and password and return a Bearer JWT."""
    user, token = authenticate_user(db, payload)
    return AuthTokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user),
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)) -> UserResponse:
    """Return the authenticated user and their optional dietary profile."""
    return UserResponse.model_validate(current_user)


@router.put("/profile", response_model=DietaryProfileResponse)
def put_profile(
    payload: DietaryProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DietaryProfileResponse:
    """Update optional dietary preferences and declared conditions."""
    profile = update_dietary_profile(db, current_user, payload)
    return DietaryProfileResponse.model_validate(profile)
