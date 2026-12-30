"""Open Food Facts API client and normalization helpers."""

import logging
import re
import time
from typing import Any, Dict, List, Optional

import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)

OFF_BASE_URL = "https://world.openfoodfacts.org"
OFF_PRODUCT_FIELDS = ",".join(
    [
        "code",
        "product_name",
        "product_name_en",
        "brands",
        "quantity",
        "image_front_url",
        "image_url",
        "serving_size",
        "serving_quantity",
        "ingredients_text",
        "ingredients_text_en",
        "ingredients_text_with_allergens",
        "ingredients",
        "nutriments",
        "packaging",
        "packaging_materials_tags",
        "packaging_recycling_tags",
        "allergens_tags",
        "traces_tags",
    ]
)

TRANSIENT_STATUS_CODES = {429, 500, 502, 503, 504}
MAX_OFF_ATTEMPTS = 2


class OpenFoodFactsError(Exception):
    """Raised when Open Food Facts cannot be reached or returns an error (user-safe message)."""


def _to_float_or_none(value: Any) -> Optional[float]:
    """Convert numeric values to float, returning None if missing or non-numeric."""
    if value is None or value == "":
        return None
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    return parsed


def _extract_serving_grams(serving_text: Optional[str], serving_quantity: Any) -> Optional[float]:
    """Extract serving size in grams if explicitly provided."""
    qty = _to_float_or_none(serving_quantity)
    if qty is not None and qty > 0:
        return round(qty, 2)
    if not serving_text:
        return None
    match = re.search(r"(\d+(?:\.\d+)?)\s*g\b", serving_text, flags=re.IGNORECASE)
    if match:
        return round(float(match.group(1)), 2)
    return None


def _clean_off_tag(tag: str) -> str:
    """Strip language prefix like 'en:' from Open Food Facts tags."""
    if ":" in tag:
        tag = tag.split(":", 1)[1]
    return tag.replace("-", " ").strip().lower()


def _extract_packaging(raw: Dict[str, Any]) -> Dict[str, Optional[str]]:
    """Extract only supported packaging attributes without inventing scores."""
    packaging_text = (raw.get("packaging") or "").strip() or None
    material_tags = [_clean_off_tag(t) for t in (raw.get("packaging_materials_tags") or []) if t]
    recycling_tags = [_clean_off_tag(t) for t in (raw.get("packaging_recycling_tags") or []) if t]

    packaging_material = ", ".join(dict.fromkeys(material_tags))[:120] if material_tags else None
    recyclability_info = ", ".join(dict.fromkeys(recycling_tags))[:120] if recycling_tags else None

    return {
        "packaging_type": packaging_text[:100] if packaging_text else None,
        "packaging_material": packaging_material,
        "recyclability_info": recyclability_info,
    }


def _extract_allergens(raw: Dict[str, Any]) -> List[Dict[str, str]]:
    """Extract label-declared allergens and 'may contain' traces from OFF tags."""
    items: List[Dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    for tag in raw.get("allergens_tags") or []:
        name = _clean_off_tag(str(tag))
        if name and (name, "confirmed_label") not in seen:
            seen.add((name, "confirmed_label"))
            items.append({"name": name, "presence_type": "confirmed_label"})

    for tag in raw.get("traces_tags") or []:
        name = _clean_off_tag(str(tag))
        if name and (name, "may_contain") not in seen:
            seen.add((name, "may_contain"))
            items.append({"name": name, "presence_type": "may_contain"})

    return items


def normalize_off_product(raw: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Normalize an Open Food Facts product payload; missing nutrients stay None."""
    name = (raw.get("product_name_en") or raw.get("product_name") or "").strip()
    barcode = (raw.get("code") or "").strip() or None
    if not name and not barcode:
        return None
    if not name:
        name = f"Unnamed Product ({barcode})"

    nutriments = raw.get("nutriments") or {}
    calories_kcal = _to_float_or_none(nutriments.get("energy-kcal_100g"))
    if calories_kcal is None:
        energy_kj = _to_float_or_none(nutriments.get("energy-kj_100g"))
        if energy_kj is not None:
            calories_kcal = round(energy_kj / 4.184, 2)

    sodium_g = _to_float_or_none(nutriments.get("sodium_100g"))
    if sodium_g is not None:
        sodium_mg = round(sodium_g * 1000.0, 2)
    else:
        salt_g = _to_float_or_none(nutriments.get("salt_100g"))
        sodium_mg = round((salt_g / 2.5) * 1000.0, 2) if salt_g is not None else None

    serving_text = (raw.get("serving_size") or "").strip()[:100] or None
    package_quantity = (raw.get("quantity") or "").strip()[:100] or None
    serving_g = _extract_serving_grams(serving_text, raw.get("serving_quantity"))

    ingredients_text = (
        raw.get("ingredients_text_en") or raw.get("ingredients_text") or ""
    ).strip()
    if not ingredients_text and raw.get("ingredients_text_with_allergens"):
        ingredients_text = re.sub(
            r"<[^>]+>", "", str(raw["ingredients_text_with_allergens"])
        ).strip()
    if not ingredients_text and isinstance(raw.get("ingredients"), list):
        parts = [
            str(item.get("text", "")).strip()
            for item in raw["ingredients"]
            if isinstance(item, dict) and item.get("text")
        ]
        if parts:
            ingredients_text = ", ".join(parts)
    ingredients_text_clean = ingredients_text or None

    brand = (raw.get("brands") or "").strip()[:255] or None
    image_url = (raw.get("image_front_url") or raw.get("image_url") or "").strip() or None

    packaging = _extract_packaging(raw)

    return {
        "barcode": barcode[:64] if barcode else None,
        "name": name[:255],
        "brand": brand,
        "package_size": package_quantity,
        "image_url": image_url,
        "serving_size_text": serving_text or package_quantity,
        "serving_size_g": serving_g,
        "raw_ingredients_text": ingredients_text_clean,
        "packaging_type": packaging["packaging_type"],
        "packaging_material": packaging["packaging_material"],
        "recyclability_info": packaging["recyclability_info"],
        "data_source": "open_food_facts",
        "nutrition": {
            "basis": "per_100g",
            "calories_kcal": calories_kcal,
            "protein_g": _to_float_or_none(nutriments.get("proteins_100g")),
            "carbohydrates_g": _to_float_or_none(nutriments.get("carbohydrates_100g")),
            "sugar_g": _to_float_or_none(nutriments.get("sugars_100g")),
            "total_fat_g": _to_float_or_none(nutriments.get("fat_100g")),
            "saturated_fat_g": _to_float_or_none(nutriments.get("saturated-fat_100g")),
            "sodium_mg": sodium_mg,
            "dietary_fiber_g": _to_float_or_none(nutriments.get("fiber_100g")),
        },
        "allergens": _extract_allergens(raw),
    }


def _request_off_json(
    url: str,
    params: Dict[str, Any],
    timeout: float = 8.0,
) -> Dict[str, Any]:
    """Execute an Open Food Facts GET request with bounded retry and sanitized errors."""
    settings = get_settings()
    headers = {"User-Agent": settings.openfoodfacts_user_agent}

    for attempt in range(1, MAX_OFF_ATTEMPTS + 1):
        try:
            with httpx.Client(timeout=timeout, headers=headers) as client:
                response = client.get(url, params=params)
                if response.status_code in TRANSIENT_STATUS_CODES:
                    logger.warning(
                        "Open Food Facts transient HTTP %s on attempt %s/%s",
                        response.status_code,
                        attempt,
                        MAX_OFF_ATTEMPTS,
                    )
                    if attempt < MAX_OFF_ATTEMPTS:
                        time.sleep(0.4 * attempt)
                        continue
                    raise OpenFoodFactsError(
                        "Product search is temporarily unavailable. Please try again."
                    )
                response.raise_for_status()
                return response.json()
        except OpenFoodFactsError:
            raise
        except httpx.TimeoutException as exc:
            logger.warning(
                "Open Food Facts timeout on attempt %s/%s: %s",
                attempt,
                MAX_OFF_ATTEMPTS,
                exc.__class__.__name__,
            )
            if attempt < MAX_OFF_ATTEMPTS:
                time.sleep(0.4 * attempt)
                continue
            raise OpenFoodFactsError(
                "We could not connect to the product database. Please try again."
            ) from exc
        except httpx.HTTPStatusError as exc:
            logger.warning(
                "Open Food Facts HTTP error %s", exc.response.status_code
            )
            raise OpenFoodFactsError(
                "Product search is temporarily unavailable. Please try again."
            ) from exc
        except (httpx.HTTPError, ValueError) as exc:
            logger.warning("Open Food Facts request failed: %s", exc.__class__.__name__)
            raise OpenFoodFactsError(
                "We could not connect to the product database."
            ) from exc

    raise OpenFoodFactsError("Product search is temporarily unavailable. Please try again.")


def fetch_product_by_barcode(barcode: str, timeout: float = 8.0) -> Optional[Dict[str, Any]]:
    """Fetch and normalize a single product from Open Food Facts by barcode."""
    url = f"{OFF_BASE_URL}/api/v2/product/{barcode}.json"
    params = {"fields": OFF_PRODUCT_FIELDS}
    payload = _request_off_json(url, params=params, timeout=timeout)

    if payload.get("status") != 1 or not payload.get("product"):
        return None

    return normalize_off_product(payload["product"])


def search_off_products(
    query: str,
    page: int = 1,
    page_size: int = 20,
    timeout: float = 8.0,
) -> List[Dict[str, Any]]:
    """Search Open Food Facts products by text query."""
    url = f"{OFF_BASE_URL}/cgi/search.pl"
    params = {
        "search_terms": query,
        "search_simple": 1,
        "action": "process",
        "json": 1,
        "page": page,
        "page_size": page_size,
        "fields": OFF_PRODUCT_FIELDS,
    }
    payload = _request_off_json(url, params=params, timeout=timeout)

    results: List[Dict[str, Any]] = []
    for raw in payload.get("products") or []:
        normalized = normalize_off_product(raw)
        if normalized is not None:
            results.append(normalized)
    return results
