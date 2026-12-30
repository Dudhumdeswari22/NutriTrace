"""Tests for Phase 2: Food Label Upload, Preprocessing, OCR Extraction, and Verification."""

import io
import uuid
from typing import List

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont
from pytest import MonkeyPatch

from app.schemas.label import OCRLineBox
from app.services.image_preprocessor import MAX_FILE_SIZE_BYTES
from app.services.ocr_engine import BaseOCREngine


def _render_label_png() -> bytes:
    """Render a realistic synthetic packaged-food label PNG for real RapidOCR testing."""
    img = Image.new("RGB", (900, 700), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=22)

    lines = [
        "Product Name: Spiced Oat Crackers",
        "Brand: NutriDemo",
        "Net Weight: 150 g",
        "FSSAI Lic. No. 10012011000123",
        "Ingredients: Wholegrain Oats (60%), Chocolate Coating (Sugar, Cocoa Solids,",
        "Emulsifier (INS 322)), Acidity Regulator (INS 330), Salt",
        "Contains: Oats, Soy",
        "May Contain: Milk, Peanuts",
        "Nutrition Facts (Per 100g)",
        "Serving Size: 30 g",
        "Energy: 440 kcal",
        "Protein: 9.2 g",
        "Carbohydrate: 64.0 g",
        "Total Sugars: 18.0 g",
        "Total Fat: 14.5 g",
        "Saturated Fat: 4.2 g",
        "Sodium: 420 mg",
    ]
    y = 25
    for line in lines:
        draw.text((30, y), line, fill=(0, 0, 0), font=font)
        y += 38

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _make_blank_png(width: int = 300, height: int = 200) -> bytes:
    img = Image.new("RGB", (width, height), color=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


class _FakeOCREngine(BaseOCREngine):
    name = "fake_ocr"

    def __init__(self, lines: List[OCRLineBox]) -> None:
        self._lines = lines

    def extract_lines(self, image: Image.Image) -> List[OCRLineBox]:  # noqa: ARG002
        return self._lines


def test_real_rapidocr_upload_extract_correct_and_confirm(client: TestClient) -> None:
    png_bytes = _render_label_png()

    upload_res = client.post(
        "/api/v1/labels/upload",
        files={"file": ("oat_crackers.png", png_bytes, "image/png")},
    )
    assert upload_res.status_code == 201
    body = upload_res.json()
    label_id = body["label_id"]
    assert body["status"] == "extracted"
    assert body["ocr_engine"] == "rapidocr_onnxruntime"
    assert body["extraction"]["validation"]["requires_human_verification"] is True
    assert "Spiced Oat Crackers" in body["extraction"]["raw_ocr_text"]

    # Retrieve GET /labels/{label_id} and /extraction
    get_res = client.get(f"/api/v1/labels/{label_id}")
    assert get_res.status_code == 200
    ext_res = client.get(f"/api/v1/labels/{label_id}/extraction")
    assert ext_res.status_code == 200
    assert ext_res.json()["schema_version"] == "1.0.0"

    # Submit human corrections before confirming
    corr_res = client.put(
        f"/api/v1/labels/{label_id}/corrections",
        json={
            "product_name": "Spiced Oat Crackers (Verified)",
            "brand": "NutriDemo",
            "serving_size_text": "30 g",
            "serving_size_g": 30.0,
            "raw_ingredients_text": (
                "Wholegrain Oats (60%), Chocolate Coating (Sugar, Cocoa Solids, "
                "Emulsifier (INS 322)), Acidity Regulator (INS 330), Salt"
            ),
            "calories_kcal": 440.0,
            "total_sugars_g": 18.0,
            "sodium_mg": 420.0,
            "contains_allergens": ["oats", "soy"],
            "may_contain_allergens": ["milk", "peanuts"],
        },
    )
    assert corr_res.status_code == 200
    assert corr_res.json()["status"] == "corrected"

    # Confirm -> persists FoodProduct and runs Phase 1 deterministic analysis
    conf_res = client.post(f"/api/v1/labels/{label_id}/confirm")
    assert conf_res.status_code == 200
    conf_body = conf_res.json()
    assert conf_body["status"] == "confirmed"
    assert conf_body["analysis"]["product_name"] == "Spiced Oat Crackers (Verified)"
    assert conf_body["analysis"]["nova"]["nova_group"] == 4
    assert conf_body["analysis"]["nutrition"]["metrics"]["dietary_fiber_g"]["per_100g"] is None
    assert conf_body["analysis"]["ai_explanation_text"] is None

    # Double confirm returns 409
    dup_conf = client.post(f"/api/v1/labels/{label_id}/confirm")
    assert dup_conf.status_code == 409


def test_invalid_format_oversized_small_and_corrupted_images(client: TestClient) -> None:
    # 1. Invalid file format / signature
    res_txt = client.post(
        "/api/v1/labels/upload",
        files={"file": ("notes.txt", b"hello world", "text/plain")},
    )
    assert res_txt.status_code == 422

    # 2. Fake PNG extension with wrong magic bytes
    res_fake = client.post(
        "/api/v1/labels/upload",
        files={"file": ("fake.png", b"not-a-png-at-all", "image/png")},
    )
    assert res_fake.status_code == 422

    # 3. Corrupted PNG (valid header + garbage)
    res_corrupt = client.post(
        "/api/v1/labels/upload",
        files={"file": ("corrupt.png", b"\x89PNG\r\n\x1a\n" + b"corrupt", "image/png")},
    )
    assert res_corrupt.status_code == 422

    # 4. Too small dimensions
    small_png = _make_blank_png(50, 50)
    res_small = client.post(
        "/api/v1/labels/upload",
        files={"file": ("small.png", small_png, "image/png")},
    )
    assert res_small.status_code == 422

    # 5. Oversized payload
    oversized = b"\xff\xd8\xff" + (b"\x00" * MAX_FILE_SIZE_BYTES)
    res_big = client.post(
        "/api/v1/labels/upload",
        files={"file": ("huge.jpg", oversized, "image/jpeg")},
    )
    assert res_big.status_code == 422


def test_rotated_exif_image_preprocessing(
    client: TestClient, monkeypatch: MonkeyPatch
) -> None:
    # Create a 200x400 JPEG with EXIF Orientation=6 (rotated 90 deg)
    img = Image.new("RGB", (200, 400), color=(255, 255, 255))
    exif = img.getexif()
    exif[274] = 6  # Orientation = Rotate 90 CW
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=exif)

    fake = _FakeOCREngine(
        [
            OCRLineBox(text="Product Name: Rotated Juice", confidence=0.92),
            OCRLineBox(text="Ingredients: Water, Sugar", confidence=0.90),
        ]
    )
    monkeypatch.setattr("app.services.label_service.get_ocr_engine", lambda: fake)

    res = client.post(
        "/api/v1/labels/upload",
        files={"file": ("rotated.jpg", buf.getvalue(), "image/jpeg")},
    )
    assert res.status_code == 201
    body = res.json()
    # After EXIF transpose, width/height should be swapped to 400x200
    assert body["image_width"] == 400
    assert body["image_height"] == 200


def test_low_confidence_and_implausible_ocr_warnings(
    client: TestClient, monkeypatch: MonkeyPatch
) -> None:
    fake = _FakeOCREngine(
        [
            OCRLineBox(text="Product Name: Blurry Snack", confidence=0.45),
            OCRLineBox(text="Ingredients: Wheat Flour, INS 330", confidence=0.52),
            OCRLineBox(text="Total Fat: 5.0 g", confidence=0.60),
            OCRLineBox(text="Saturated Fat: 12.0 g", confidence=0.58),  # > total_fat -> warning
        ]
    )
    monkeypatch.setattr("app.services.label_service.get_ocr_engine", lambda: fake)

    res = client.post(
        "/api/v1/labels/upload",
        files={"file": ("blurry.png", _make_blank_png(), "image/png")},
    )
    assert res.status_code == 201
    val = res.json()["extraction"]["validation"]
    assert val["validation_status"] == "low_confidence"
    assert val["requires_human_verification"] is True
    assert "product_name" in val["low_confidence_fields"]
    assert "raw_ingredients_text" in val["low_confidence_fields"]
    assert "nutrition.protein_g" in val["missing_fields"]
    assert any("saturated fat greater than total fat" in w.lower() for w in val["warnings"])


def test_label_not_found_returns_404(client: TestClient) -> None:
    missing_id = uuid.uuid4()
    assert client.get(f"/api/v1/labels/{missing_id}").status_code == 404
    assert client.get(f"/api/v1/labels/{missing_id}/extraction").status_code == 404
    assert (
        client.put(f"/api/v1/labels/{missing_id}/corrections", json={"brand": "X"}).status_code
        == 404
    )
    assert client.post(f"/api/v1/labels/{missing_id}/confirm").status_code == 404


def test_user_ownership_isolation_on_labels(
    client: TestClient, monkeypatch: MonkeyPatch
) -> None:
    fake = _FakeOCREngine([OCRLineBox(text="Product Name: Private Label", confidence=0.9)])
    monkeypatch.setattr("app.services.label_service.get_ocr_engine", lambda: fake)

    user_a = client.post(
        "/api/v1/auth/register",
        json={"name": "User A", "email": "usera@example.com", "password": "Password123!"},
    ).json()["access_token"]
    user_b = client.post(
        "/api/v1/auth/register",
        json={"name": "User B", "email": "userb@example.com", "password": "Password123!"},
    ).json()["access_token"]

    up_res = client.post(
        "/api/v1/labels/upload",
        headers={"Authorization": f"Bearer {user_a}"},
        files={"file": ("private.png", _make_blank_png(), "image/png")},
    )
    assert up_res.status_code == 201
    label_id = up_res.json()["label_id"]

    # Anonymous user gets 401
    assert client.get(f"/api/v1/labels/{label_id}").status_code == 401
    # Different user gets 403
    assert (
        client.get(
            f"/api/v1/labels/{label_id}",
            headers={"Authorization": f"Bearer {user_b}"},
        ).status_code
        == 403
    )
    # Owner gets 200
    assert (
        client.get(
            f"/api/v1/labels/{label_id}",
            headers={"Authorization": f"Bearer {user_a}"},
        ).status_code
        == 200
    )


def test_fssai_multiline_and_percentage_confusion_flag(
    client: TestClient, monkeypatch: MonkeyPatch
) -> None:
    fake = _FakeOCREngine(
        [
            OCRLineBox(text="Product Name: Masala Oats", confidence=0.93),
            OCRLineBox(text="FSSAI", confidence=0.88),
            OCRLineBox(text="10012 01100 0123", confidence=0.85),
            OCRLineBox(text="Ingredients: Oats (6o%), Salt", confidence=0.90),
        ]
    )
    monkeypatch.setattr("app.services.label_service.get_ocr_engine", lambda: fake)

    res = client.post(
        "/api/v1/labels/upload",
        files={"file": ("oats.png", _make_blank_png(), "image/png")},
    )
    assert res.status_code == 201
    ext = res.json()["extraction"]
    assert ext["product_info"]["fssai_license"]["value"] == "10012011000123"
    # Raw OCR text is preserved (not silently rewritten to 60%)
    assert "6o%" in ext["ingredients"]["raw_ingredients_text"]
    assert "raw_ingredients_text" in ext["validation"]["low_confidence_fields"]
    assert any("6o%" in w for w in ext["validation"]["warnings"])
