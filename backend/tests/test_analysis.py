"""Unit and integration tests for NutriTrace deterministic analysis engines."""

import uuid

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.ingredient import Allergen, ProductAllergen
from app.models.product import FoodProduct, NutritionFacts
from app.services.ingredient_normalizer import normalize_ingredients_list


def _seed_choco_biscuit(db_session: Session) -> FoodProduct:
    product = FoodProduct(
        barcode="8901111222233",
        name="Demo Choco Cream Biscuit",
        brand="DemoFoods",
        serving_size_text="25 g",
        serving_size_g=25,
        raw_ingredients_text=(
            "Refined Wheat Flour (45%), Sugar, Vegetable Oil, Invert Sugar Syrup, "
            "Cocoa Solids, Milk Solids, Emulsifier (INS 322), Acidity Regulator (E330), "
            "Mystery Botanical Extract"
        ),
        packaging_type="Plastic wrapper",
        packaging_material=None,
        recyclability_info=None,
        data_source="demo",
    )
    db_session.add(product)
    db_session.flush()

    facts = NutritionFacts(
        product_id=product.id,
        basis="per_100g",
        calories_kcal=480,
        protein_g=6.0,
        carbohydrates_g=68.0,
        sugar_g=28.0,
        total_fat_g=20.0,
        saturated_fat_g=9.5,
        sodium_mg=320.0,
        dietary_fiber_g=None,  # Missing intentionally -> must stay None
    )
    db_session.add(facts)

    wheat = Allergen(name="wheat", fssai_major_allergen=True)
    peanut = Allergen(name="peanuts", fssai_major_allergen=True)
    db_session.add_all([wheat, peanut])
    db_session.flush()

    db_session.add_all(
        [
            ProductAllergen(
                product_id=product.id, allergen_id=wheat.id, presence_type="confirmed_label"
            ),
            ProductAllergen(
                product_id=product.id, allergen_id=peanut.id, presence_type="may_contain"
            ),
        ]
    )
    db_session.commit()
    db_session.refresh(product)
    return product


def test_ingredient_normalizer_ins_and_unknown_handling() -> None:
    parsed = normalize_ingredients_list(
        "Wholegrain Oats (62%), Acidity Regulator (INS 330), E330, Unfamiliar Herb X"
    )
    assert len(parsed) == 4
    assert parsed[0]["normalized_name"] == "Wholegrain Oats"
    assert parsed[0]["known"] is True
    assert parsed[1]["normalized_name"] == "Citric Acid"
    assert parsed[2]["normalized_name"] == "Citric Acid"
    assert parsed[3]["known"] is False
    assert parsed[3]["regulatory_status"] == "Insufficient evidence"


def test_full_deterministic_analysis_flow_and_retrieval(
    client: TestClient, db_session: Session
) -> None:
    product = _seed_choco_biscuit(db_session)

    # Register user with vegan + diabetes preferences
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Test User",
            "email": "det@example.com",
            "password": "StrongPassword123",
        },
    )
    assert reg_res.status_code == 201
    token = reg_res.json()["access_token"]

    prof_res = client.put(
        "/api/v1/auth/profile",
        headers={"Authorization": f"Bearer {token}"},
        json={"vegan": True, "gluten_avoidance": True, "diabetes": True},
    )
    assert prof_res.status_code == 200

    # GET before POST returns 404
    pre_get = client.get(f"/api/v1/analysis/{product.id}")
    assert pre_get.status_code == 404

    # Run complete analysis
    post_res = client.post(
        f"/api/v1/analysis/{product.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert post_res.status_code == 201
    body = post_res.json()
    assert body["ai_explanation_text"] is None

    # Ingredients: INS 322, E330, and 1 unknown
    ing = body["ingredients"]
    assert ing["total_ingredients"] == 9
    assert ing["unknown_ingredients"] == 1
    assert any(i["normalized_name"] == "Citric Acid" for i in ing["items"])

    # Nutrition: per-serving (25g -> 0.25x) and missing fiber stays None
    nut = body["nutrition"]
    assert nut["metrics"]["sugar_g"]["per_100g"] == 28.0
    assert nut["metrics"]["sugar_g"]["per_serving"] == 7.0
    assert nut["metrics"]["dietary_fiber_g"]["per_100g"] is None
    assert "dietary_fiber_g" in nut["missing_nutrients"]
    sugar_flag = next(f for f in nut["threshold_flags"] if f["nutrient"] == "sugar_g")
    assert sugar_flag["level"] == "high"
    assert "Codex" in sugar_flag["source"]
    assert "WHO" in sugar_flag["daily_guideline"]

    # NOVA: Group 4 due to Invert Sugar Syrup + Lecithin
    assert body["nova"]["nova_group"] == 4
    assert body["nova"]["status"] == "classified"

    # Allergens & FSSAI: wheat confirmed, peanuts may_contain, generic vegetable oil flagged
    ar = body["allergen_regulatory"]
    assert any(a["name"] == "wheat" for a in ar["confirmed_allergens"])
    assert any(a["name"] == "peanuts" for a in ar["may_contain_warnings"])
    assert any(
        c["check_name"] == "Specific Edible Vegetable Oil Source" and c["status"] == "attention"
        for c in ar["fssai_checks"]
    )

    # Suitability: Vegan Not suitable (milk solids), Gluten Not suitable, Diabetes Not suitable
    suit = body["suitability"]
    assert suit["overall_preference_status"] == "Not suitable"
    assert suit["overall_health_observation_status"] == "Not suitable"
    assert "not medical advice" in suit["disclaimer"].lower()

    # Environmental: partial packaging, carbon footprint Not available
    env = body["environmental"]
    assert env["recyclability_status"] == "partial"
    assert env["carbon_footprint_status"] == "Not available"

    # GET persisted analysis
    get_res = client.get(f"/api/v1/analysis/{product.id}")
    assert get_res.status_code == 200
    assert get_res.json()["analysis_id"] == body["analysis_id"]


def test_sub_endpoints_and_missing_data_product(
    client: TestClient, db_session: Session
) -> None:
    # Product with no ingredients and no nutrition
    incomplete = FoodProduct(name="Empty Label Product", data_source="demo")
    db_session.add(incomplete)
    db_session.commit()
    db_session.refresh(incomplete)

    nut_res = client.get(f"/api/v1/analysis/{incomplete.id}/nutrition")
    assert nut_res.status_code == 200
    assert nut_res.json()["nutrition_available"] is False

    ing_res = client.get(f"/api/v1/analysis/{incomplete.id}/ingredients")
    assert ing_res.status_code == 200
    assert ing_res.json()["raw_ingredients_present"] is False

    nova_res = client.get(f"/api/v1/analysis/{incomplete.id}/nova")
    assert nova_res.status_code == 200
    assert nova_res.json()["nova_group"] is None
    assert nova_res.json()["status"] == "insufficient_evidence"

    suit_res = client.get(
        f"/api/v1/analysis/{incomplete.id}/suitability?vegetarian=true&diabetes=true"
    )
    assert suit_res.status_code == 200
    assert suit_res.json()["overall_preference_status"] == "Insufficient information"
    assert suit_res.json()["overall_health_observation_status"] == "Insufficient information"

    # Unknown product returns 404
    missing_res = client.get(f"/api/v1/analysis/{uuid.uuid4()}/nova")
    assert missing_res.status_code == 404


def test_nova_group_1_minimally_processed(
    client: TestClient, db_session: Session
) -> None:
    oats = FoodProduct(
        name="Plain Rolled Oats",
        raw_ingredients_text="Wholegrain Oats (100%)",
        data_source="demo",
    )
    db_session.add(oats)
    db_session.commit()
    db_session.refresh(oats)

    res = client.get(f"/api/v1/analysis/{oats.id}/nova")
    assert res.status_code == 200
    assert res.json()["nova_group"] == 1
    assert res.json()["status"] == "classified"


def test_nested_ingredients_unknown_ins_and_unit_parenthetical() -> None:
    parsed = normalize_ingredients_list(
        "Chocolate Coating (Sugar, Cocoa Solids, Emulsifier (INS 322)), Water (330 ml), Stabilizer (INS 9999)"
    )
    names = [p["normalized_name"] for p in parsed]
    assert "Sugar (Sucrose)" in names
    assert "Cocoa Solids" in names
    assert "Lecithin (Soy / Sunflower)" in names
    # "Water (330 ml)" must NOT be misclassified as Citric Acid (INS 330)
    assert "Citric Acid" not in names
    assert "Water" in names
    # Unknown INS number stays Insufficient evidence, never assumed harmful
    unknown_ins = next(p for p in parsed if "9999" in p["original_text"])
    assert unknown_ins["known"] is False
    assert unknown_ins["ins_e_number"] == "INS/E 9999"
    assert unknown_ins["regulatory_status"] == "Insufficient evidence"


def test_nova_refuses_classification_when_mostly_unknown(
    client: TestClient, db_session: Session
) -> None:
    product = FoodProduct(
        name="Unfamiliar Regional Mix",
        raw_ingredients_text="Herb Alpha, Spice Beta, Seed Gamma, Salt",
        data_source="demo",
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)

    res = client.get(f"/api/v1/analysis/{product.id}/nova")
    assert res.status_code == 200
    body = res.json()
    assert body["nova_group"] is None
    assert body["status"] == "insufficient_evidence"


def test_conflicting_allergen_claim_and_negated_free_from(
    client: TestClient, db_session: Session
) -> None:
    # 1. Purely "gluten-free" oats without wheat should NOT infer gluten
    safe_oats = FoodProduct(
        name="Gluten-Free Oats",
        raw_ingredients_text="Gluten-Free Wholegrain Oats",
        data_source="demo",
    )
    # 2. Conflicting claim: "Gluten-free" alongside Refined Wheat Flour
    conflict = FoodProduct(
        name="Conflicting Label",
        raw_ingredients_text="Gluten-Free Blend, Refined Wheat Flour",
        data_source="demo",
    )
    db_session.add_all([safe_oats, conflict])
    db_session.commit()
    db_session.refresh(safe_oats)
    db_session.refresh(conflict)

    res_safe = client.post(f"/api/v1/analysis/{safe_oats.id}")
    assert res_safe.status_code == 201
    assert res_safe.json()["allergen_regulatory"]["inferred_allergens"] == []

    res_conflict = client.post(f"/api/v1/analysis/{conflict.id}")
    assert res_conflict.status_code == 201
    checks = res_conflict.json()["allergen_regulatory"]["fssai_checks"]
    assert any(
        c["check_name"] == "Conflicting Allergen Claim" and c["status"] == "attention"
        for c in checks
    )


def test_invalid_serving_size_and_full_packaging_limitations(
    client: TestClient, db_session: Session
) -> None:
    product = FoodProduct(
        name="Zero Serving Size Test",
        serving_size_text="0 g",
        serving_size_g=0,
        packaging_type="Carton",
        packaging_material="Paperboard",
        recyclability_info="Recyclable paperboard",
        data_source="demo",
    )
    db_session.add(product)
    db_session.flush()
    db_session.add(
        NutritionFacts(
            product_id=product.id,
            basis="per_100g",
            calories_kcal=100,
            sugar_g=4.0,
            sodium_mg=None,
        )
    )
    db_session.commit()
    db_session.refresh(product)

    res = client.post(f"/api/v1/analysis/{product.id}")
    assert res.status_code == 201
    body = res.json()

    # Invalid serving size (0g) must not compute per_serving
    assert body["nutrition"]["metrics"]["sugar_g"]["per_serving"] is None
    assert body["nutrition"]["metrics"]["sodium_mg"]["per_100g"] is None
    # Verify Codex/UK FSA source separation from WHO daily guideline
    sugar_flag = next(
        f for f in body["nutrition"]["threshold_flags"] if f["nutrient"] == "sugar_g"
    )
    assert "Codex" in sugar_flag["source"]
    assert "WHO" in sugar_flag["daily_guideline"]

    # Environmental: recyclability available, but carbon footprint still Not available
    env = body["environmental"]
    assert env["recyclability_status"] == "available"
    assert env["carbon_footprint_status"] == "Not available"
    assert "does not imply low lifecycle" in env["limitations"].lower()
