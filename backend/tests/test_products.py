"""Tests for product search, Open Food Facts barcode lookup, detail, and comparison."""

import uuid

from fastapi.testclient import TestClient
from pytest import MonkeyPatch
from sqlalchemy.orm import Session

from app.models.product import FoodProduct, NutritionFacts
from app.services.openfoodfacts_service import OpenFoodFactsError, normalize_off_product


def _sample_off_raw() -> dict:
    return {
        "code": "8901234567890",
        "product_name": "Sample Spiced Oat Crackers",
        "brands": "NutriDemo",
        "serving_size": "30 g",
        "serving_quantity": 30,
        "ingredients_text": "Wholegrain oats, vegetable oil, salt, INS 330",
        "nutriments": {
            "energy-kcal_100g": 450,
            "proteins_100g": 9.5,
            "carbohydrates_100g": 62.0,
            "sugars_100g": 4.2,
            "fat_100g": 16.0,
            "saturated-fat_100g": 3.1,
            "sodium_100g": 0.48,
            # fiber_100g intentionally omitted -> must stay None
        },
        "packaging": "Cardboard box, inner plastic pouch",
        "packaging_materials_tags": ["en:cardboard", "en:plastic"],
        "packaging_recycling_tags": ["en:recycle-cardboard"],
        "allergens_tags": ["en:gluten"],
        "traces_tags": ["en:milk"],
    }


def test_barcode_lookup_caches_and_preserves_null_nutrients(
    client: TestClient, monkeypatch: MonkeyPatch
) -> None:
    calls = {"count": 0}

    def fake_fetch(barcode: str, timeout: float = 8.0):  # noqa: ARG001
        calls["count"] += 1
        return normalize_off_product(_sample_off_raw())

    monkeypatch.setattr(
        "app.services.product_service.fetch_product_by_barcode",
        fake_fetch,
    )

    res = client.get("/api/v1/products/barcode/8901234567890")
    assert res.status_code == 200
    body = res.json()
    assert body["name"] == "Sample Spiced Oat Crackers"
    assert body["data_source"] == "open_food_facts"
    assert body["nutrition_facts"]["sodium_mg"] == 480.0
    assert body["nutrition_facts"]["dietary_fiber_g"] is None
    assert len(body["allergens"]) == 2
    assert any(
        a["name"] == "gluten" and a["presence_type"] == "confirmed_label"
        for a in body["allergens"]
    )
    assert any(
        a["name"] == "milk" and a["presence_type"] == "may_contain"
        for a in body["allergens"]
    )
    assert "lifecycle carbon footprint" in body["packaging"]["limitations"].lower()
    assert calls["count"] == 1

    # Second lookup should be served from local DB cache
    res2 = client.get("/api/v1/products/barcode/8901234567890")
    assert res2.status_code == 200
    assert res2.json()["id"] == body["id"]
    assert calls["count"] == 1

    # Detail endpoint by UUID
    detail_res = client.get(f"/api/v1/products/{body['id']}")
    assert detail_res.status_code == 200
    assert detail_res.json()["barcode"] == "8901234567890"


def test_barcode_not_found_and_external_error(
    client: TestClient, monkeypatch: MonkeyPatch
) -> None:
    monkeypatch.setattr(
        "app.services.product_service.fetch_product_by_barcode",
        lambda barcode, timeout=8.0: None,
    )
    res_404 = client.get("/api/v1/products/barcode/0000000000000")
    assert res_404.status_code == 404

    def raise_off_error(barcode: str, timeout: float = 8.0):
        raise OpenFoodFactsError("Connection timed out")

    monkeypatch.setattr(
        "app.services.product_service.fetch_product_by_barcode",
        raise_off_error,
    )
    res_502 = client.get("/api/v1/products/barcode/1111111111111")
    assert res_502.status_code == 502


def test_search_fallback_to_local_when_off_unavailable(
    client: TestClient, db_session: Session, monkeypatch: MonkeyPatch
) -> None:
    product = FoodProduct(
        barcode="8909999999999",
        name="Local Millet Cookies",
        brand="DemoBrand",
        data_source="demo",
    )
    db_session.add(product)
    db_session.flush()
    db_session.add(
        NutritionFacts(
            product_id=product.id,
            basis="per_100g",
            calories_kcal=420,
            sugar_g=None,
        )
    )
    db_session.commit()

    def raise_search_error(query: str, page: int = 1, page_size: int = 20, timeout: float = 8.0):
        raise OpenFoodFactsError("Network unavailable")

    monkeypatch.setattr(
        "app.services.product_service.search_off_products",
        raise_search_error,
    )

    res = client.get("/api/v1/products/search?q=Millet")
    assert res.status_code == 200
    body = res.json()
    assert body["total_returned"] == 1
    assert body["items"][0]["name"] == "Local Millet Cookies"
    assert body["items"][0]["nutrition_facts"]["sugar_g"] is None
    assert len(body["warnings"]) == 1


def test_compare_products_endpoint(client: TestClient, db_session: Session) -> None:
    p1 = FoodProduct(name="Product A", data_source="demo")
    p2 = FoodProduct(name="Product B", data_source="demo")
    db_session.add_all([p1, p2])
    db_session.flush()
    db_session.add_all(
        [
            NutritionFacts(product_id=p1.id, basis="per_100g", calories_kcal=250, sugar_g=5),
            NutritionFacts(product_id=p2.id, basis="per_100g", calories_kcal=310, sugar_g=None),
        ]
    )
    db_session.commit()

    res = client.post(
        "/api/v1/products/compare",
        json={"product_ids": [str(p1.id), str(p2.id)]},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["basis"] == "per_100g"
    assert len(body["products"]) == 2
    assert body["products"][1]["nutrition_facts"]["sugar_g"] is None

    # Less than 2 products fails validation
    res_invalid = client.post(
        "/api/v1/products/compare",
        json={"product_ids": [str(p1.id)]},
    )
    assert res_invalid.status_code == 422

    # Missing product ID returns 404
    res_missing = client.post(
        "/api/v1/products/compare",
        json={"product_ids": [str(p1.id), str(uuid.uuid4())]},
    )
    assert res_missing.status_code == 404


def test_off_503_sanitized_message_and_ingredients_array_fallback(
    client: TestClient, monkeypatch: MonkeyPatch
) -> None:
    import httpx
    from app.services.openfoodfacts_service import search_off_products

    class _Fake503Response:
        status_code = 503

        def raise_for_status(self) -> None:
            raise httpx.HTTPStatusError(
                "503 Service Unavailable",
                request=httpx.Request("GET", "https://world.openfoodfacts.org/cgi/search.pl"),
                response=httpx.Response(503),
            )

    class _FakeClient:
        def __init__(self, *args, **kwargs) -> None:  # noqa: ARG002
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args) -> None:
            pass

        def get(self, url, params=None):  # noqa: ARG002
            return _Fake503Response()

    monkeypatch.setattr("app.services.openfoodfacts_service.httpx.Client", _FakeClient)
    monkeypatch.setattr("app.services.openfoodfacts_service.time.sleep", lambda _: None)

    try:
        search_off_products("Dairy Milk")
        assert False, "Expected OpenFoodFactsError"
    except OpenFoodFactsError as exc:
        msg = str(exc)
        assert "world.openfoodfacts.org" not in msg
        assert "503" not in msg
        assert "temporarily unavailable" in msg.lower()

    # Verify ingredients array fallback when ingredients_text is empty
    normalized = normalize_off_product(
        {
            "code": "7622201122334",
            "product_name": "Dairy Milk Chocolate",
            "brands": "Cadbury",
            "quantity": "50 g",
            "ingredients": [{"text": "Sugar"}, {"text": "Cocoa Butter"}, {"text": "Milk Solids"}],
        }
    )
    assert normalized is not None
    assert normalized["raw_ingredients_text"] == "Sugar, Cocoa Butter, Milk Solids"
