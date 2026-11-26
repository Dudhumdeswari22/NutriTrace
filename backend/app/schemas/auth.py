"""Authentication and optional dietary profile schemas."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    """Payload for registering a new NutriTrace user."""

    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    """Payload for authenticating an existing user."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class DietaryProfileUpdate(BaseModel):
    """Optional dietary preferences and declared conditions (non-medical)."""

    vegetarian: Optional[bool] = None
    vegan: Optional[bool] = None
    gluten_avoidance: Optional[bool] = None
    diabetes: Optional[bool] = None
    high_bp: Optional[bool] = None
    low_bp: Optional[bool] = None


class DietaryProfileResponse(BaseModel):
    """Serialized optional dietary profile."""

    model_config = ConfigDict(from_attributes=True)

    vegetarian: bool = False
    vegan: bool = False
    gluten_avoidance: bool = False
    diabetes: bool = False
    high_bp: bool = False
    low_bp: bool = False
    updated_at: Optional[datetime] = None


class UserResponse(BaseModel):
    """Public user representation with optional dietary profile."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    email: EmailStr
    created_at: datetime
    dietary_profile: Optional[DietaryProfileResponse] = None


class AuthTokenResponse(BaseModel):
    """JWT access token response paired with user metadata."""

    access_token: str
    token_type: str = "bearer"
    user: UserResponse
