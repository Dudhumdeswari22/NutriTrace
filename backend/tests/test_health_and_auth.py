"""Tests for health, authentication, dietary profile, and schema integrity."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.product import FoodProduct, NutritionFacts


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"


def test_register_login_me_and_profile_flow(client: TestClient) -> None:
    # Register
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Asha Rao",
            "email": "Asha@Example.com",
            "password": "StrongPassword123",
        },
    )
    assert reg_res.status_code == 201
    reg_body = reg_res.json()
    assert reg_body["token_type"] == "bearer"
    assert reg_body["user"]["email"] == "asha@example.com"
    assert reg_body["user"]["dietary_profile"]["vegetarian"] is False

    # Duplicate email returns 409
    dup_res = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Asha Duplicate",
            "email": "asha@example.com",
            "password": "StrongPassword123",
        },
    )
    assert dup_res.status_code == 409

    # Wrong password returns 401
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "asha@example.com", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # Valid login
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "asha@example.com", "password": "StrongPassword123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]

    # Unauthenticated /me returns 401
    unauth_me = client.get("/api/v1/auth/me")
    assert unauth_me.status_code == 401

    # Authenticated /me returns user + profile
    me_res = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["name"] == "Asha Rao"

    # Update optional dietary profile
    prof_res = client.put(
        "/api/v1/auth/profile",
        headers={"Authorization": f"Bearer {token}"},
        json={"vegetarian": True, "high_bp": True},
    )
    assert prof_res.status_code == 200
    prof_body = prof_res.json()
    assert prof_body["vegetarian"] is True
    assert prof_body["high_bp"] is True
    assert prof_body["vegan"] is False
    assert prof_body["diabetes"] is False


def test_missing_nutrition_fields_stay_null(db_session: Session) -> None:
    """Verify missing nutrition values persist as None and are never defaulted to 0."""
    product = FoodProduct(name="Demo Biscuit", data_source="demo")
    db_session.add(product)
    db_session.flush()

    facts = NutritionFacts(product_id=product.id, basis="per_100g", sugar_g=None)
    db_session.add(facts)
    db_session.commit()
    db_session.refresh(facts)

    assert facts.calories_kcal is None
    assert facts.sugar_g is None
    assert facts.sodium_mg is None
