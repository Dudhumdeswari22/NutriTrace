"""End-to-end workflow, history, security, and PostgreSQL readiness tests."""

import os

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from pytest import MonkeyPatch
from sqlalchemy import create_engine
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

import app.models  # noqa: F401
from app.db.base import Base
from app.schemas.label import OCRLineBox
from app.services.ocr_engine import BaseOCREngine


class _E2EOCREngine(BaseOCREngine):
    name = "e2e_mock"

    def extract_lines(self, image: Image.Image) -> list[OCRLineBox]:  # noqa: ARG002
        return [
            OCRLineBox(text="Product Name: Masala Oats", confidence=0.92),
            OCRLineBox(text="FSSAI Lic. No. 10012011000123", confidence=0.88),
            OCRLineBox(text="Ingredients: Oats (6o%), Salt, INS 330", confidence=0.86),
            OCRLineBox(text="Serving Size: 40 g", confidence=0.90),
            OCRLineBox(text="Energy: 380 kcal", confidence=0.91),
            OCRLineBox(text="Total Sugars: 2.5 g", confidence=0.89),
            OCRLineBox(text="Sodium: 450 mg", confidence=0.88),
        ]


def test_full_authenticated_e2e_workflow_and_history(
    client: TestClient, monkeypatch: MonkeyPatch
) -> None:
    """Register -> Login -> Profile -> Upload Label -> Correct -> Confirm -> History."""
    monkeypatch.setattr(
        "app.services.label_service.get_ocr_engine",
        lambda: _E2EOCREngine(),
    )

    # 1. Register
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "name": "E2E User",
            "email": "e2e@example.com",
            "password": "StrongPassword123",
        },
    )
    assert reg_res.status_code == 201

    # 2. Login
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "e2e@example.com", "password": "StrongPassword123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Update dietary profile
    prof_res = client.put(
        "/api/v1/auth/profile",
        headers=headers,
        json={"vegetarian": True, "high_bp": True},
    )
    assert prof_res.status_code == 200

    # 4. Upload label
    import io

    buf = io.BytesIO()
    Image.new("RGB", (300, 200), color=(255, 255, 255)).save(buf, format="PNG")
    up_res = client.post(
        "/api/v1/labels/upload",
        headers=headers,
        files={"file": ("masala_oats.png", buf.getvalue(), "image/png")},
    )
    assert up_res.status_code == 201
    label_id = up_res.json()["label_id"]

    # 5. Correct 6o% -> 60%
    corr_res = client.put(
        f"/api/v1/labels/{label_id}/corrections",
        headers=headers,
        json={
            "product_name": "Masala Oats (Verified)",
            "raw_ingredients_text": "Wholegrain Oats (60%), Salt, INS 330",
        },
    )
    assert corr_res.status_code == 200

    # 6. Confirm -> runs Phase 1 deterministic analysis & records history
    conf_res = client.post(f"/api/v1/labels/{label_id}/confirm", headers=headers)
    assert conf_res.status_code == 200
    conf_body = conf_res.json()
    assert conf_body["analysis"]["product_name"] == "Masala Oats (Verified)"
    assert conf_body["analysis"]["suitability"]["overall_preference_status"] == "Suitable"

    # 7. History contains the confirmed analysis
    hist_res = client.get("/api/v1/history", headers=headers)
    assert hist_res.status_code == 200
    items = hist_res.json()
    assert len(items) == 1
    assert items[0]["product_name"] == "Masala Oats (Verified)"
    assert items[0]["analysis_id"] == conf_body["analysis"]["analysis_id"]

    # Unauthenticated history returns 401
    assert client.get("/api/v1/history").status_code == 401


def test_postgresql_dialect_ddl_compilation() -> None:
    """Verify all SQLAlchemy tables, JSONB columns, and FKs compile cleanly for PostgreSQL."""
    pg_dialect = postgresql.dialect()
    compiled_tables = []
    for table in Base.metadata.sorted_tables:
        ddl = str(CreateTable(table).compile(dialect=pg_dialect))
        assert "CREATE TABLE" in ddl
        compiled_tables.append(table.name)

    assert "users" in compiled_tables
    assert "food_products" in compiled_tables
    assert "label_uploads" in compiled_tables
    assert "product_analyses" in compiled_tables
    assert "analysis_history" in compiled_tables


@pytest.mark.skipif(
    not os.environ.get("TEST_DATABASE_URL"),
    reason="Live PostgreSQL server not configured (set TEST_DATABASE_URL to run live PG tests).",
)
def test_live_postgresql_connection_and_persistence() -> None:
    """Live PostgreSQL integration check when TEST_DATABASE_URL is provided."""
    engine = create_engine(os.environ["TEST_DATABASE_URL"])
    with engine.connect() as conn:
        result = conn.execute(__import__("sqlalchemy").text("SELECT 1")).scalar()
        assert result == 1
    engine.dispose()


def test_extended_dietary_profile_and_historical_snapshot_consistency(
    client: TestClient,
) -> None:
    """Changing dietary profile later must NOT retroactively alter historical analyses."""
    from app.db.session import get_db
    from app.models.product import FoodProduct

    # Register user
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Snapshot User",
            "email": "snap@example.com",
            "password": "StrongPassword123",
        },
    )
    assert reg_res.status_code == 201
    token = reg_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Set lactose_avoidance = True + ingredients_to_avoid = "palm oil"
    prof1 = client.put(
        "/api/v1/auth/profile",
        headers=headers,
        json={
            "lactose_avoidance": True,
            "ingredients_to_avoid": "palm oil",
            "additional_notes": "Avoid dairy",
        },
    )
    assert prof1.status_code == 200
    assert prof1.json()["lactose_avoidance"] is True

    # Seed a dairy + palm oil product via overridden DB dependency
    db_gen = client.app.dependency_overrides[get_db]()
    db = next(db_gen)
    product = FoodProduct(
        name="Cream Biscuit",
        raw_ingredients_text="Refined Wheat Flour, Sugar, Palm Oil, Milk Solids",
        data_source="demo",
    )
    db.add(product)
    db.commit()
    db.refresh(product)

    # Run analysis #1 (should be Not suitable for Lactose Avoidance & Ingredients to Avoid)
    a1 = client.post(f"/api/v1/analysis/{product.id}", headers=headers)
    assert a1.status_code == 201
    a1_id = a1.json()["analysis_id"]
    assert a1.json()["suitability"]["overall_preference_status"] == "Not suitable"

    # Update profile to remove lactose_avoidance & ingredients_to_avoid
    prof2 = client.put(
        "/api/v1/auth/profile",
        headers=headers,
        json={"lactose_avoidance": False, "ingredients_to_avoid": ""},
    )
    assert prof2.status_code == 200

    # Historical analysis #1 retrieved by ID must still reflect the original profile snapshot
    hist_a1 = client.get(f"/api/v1/analysis/by-id/{a1_id}")
    assert hist_a1.status_code == 200
    assert hist_a1.json()["suitability"]["overall_preference_status"] == "Not suitable"
