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
    lactose_avoidance: Optional[bool] = None
    no_dietary_preference: Optional[bool] = None
    other_dietary_preference: Optional[str] = Field(None, max_length=255)
    ingredients_to_avoid: Optional[str] = Field(None, max_length=500)
    allergies_intolerances: Optional[str] = Field(None, max_length=500)
    diabetes: Optional[bool] = None
    high_bp: Optional[bool] = None
    low_bp: Optional[bool] = None
    other_health_observation: Optional[str] = Field(None, max_length=255)
    additional_notes: Optional[str] = Field(None, max_length=1000)


class DietaryProfileResponse(BaseModel):
    """Serialized optional dietary profile."""

    model_config = ConfigDict(from_attributes=True)

    vegetarian: bool = False
    vegan: bool = False
    gluten_avoidance: bool = False
    lactose_avoidance: bool = False
    no_dietary_preference: bool = False
    other_dietary_preference: Optional[str] = None
    ingredients_to_avoid: Optional[str] = None
    allergies_intolerances: Optional[str] = None
    diabetes: bool = False
    high_bp: bool = False
    low_bp: bool = False
    other_health_observation: Optional[str] = None
    additional_notes: Optional[str] = None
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
