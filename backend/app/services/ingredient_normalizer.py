"""Ingredient text parsing and normalization against versioned reference data."""

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache
def load_ingredients_dataset() -> Dict[str, Any]:
    """Load the versioned ingredients reference dataset."""
    path = DATA_DIR / "ingredients.json"
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _build_lookup_index() -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    """Build alias and INS/E-number lookup maps."""
    dataset = load_ingredients_dataset()
    by_alias: Dict[str, Dict[str, Any]] = {}
    by_code: Dict[str, Dict[str, Any]] = {}

    for item in dataset.get("items", []):
        for alias in item.get("aliases", []):
            key = alias.strip().lower()
            by_alias[key] = item
            # Also index INS/E-number codes like 330, e330, ins 330
            code_match = re.fullmatch(r"(?:ins\s*|e[-\s]?)?(\d{3,4}[a-z]?)", key)
            if code_match:
                by_code[code_match.group(1)] = item
    return by_alias, by_code


def split_ingredient_text(raw_text: Optional[str]) -> List[str]:
    """Split ingredient string on top-level commas/semicolons and expand compound sub-lists."""
    if not raw_text or not raw_text.strip():
        return []

    def _split_top_level(text: str) -> List[str]:
        parts: List[str] = []
        current: List[str] = []
        depth = 0
        for ch in text:
            if ch in "([":
                depth += 1
                current.append(ch)
            elif ch in ")]":
                depth = max(0, depth - 1)
                current.append(ch)
            elif ch in ",;" and depth == 0:
                token = "".join(current).strip().rstrip(".")
                if token:
                    parts.append(token)
                current = []
            else:
                current.append(ch)
        tail = "".join(current).strip().rstrip(".")
        if tail:
            parts.append(tail)
        return parts

    tokens: List[str] = []
    for token in _split_top_level(raw_text):
        # Expand compound ingredients such as "Chocolate Coating (Sugar, Cocoa Solids, Emulsifier (INS 322))"
        compound_match = re.match(r"^[^()]+?\(([^()]*,.*)\)\s*$", token)
        if compound_match:
            inner = compound_match.group(1)
            sub_tokens = _split_top_level(inner)
            if len(sub_tokens) > 1:
                tokens.extend(sub_tokens)
                continue
        tokens.append(token)

    return tokens


def _clean_for_matching(token: str) -> str:
    """Strip percentages and extra whitespace for alias matching."""
    cleaned = re.sub(r"\(\s*\d+(?:\.\d+)?\s*%\s*\)", "", token)
    cleaned = re.sub(r"\b\d+(?:\.\d+)?\s*%", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .:-").lower()
    return cleaned


def _extract_ins_or_e_code(text: str) -> Optional[str]:
    """Extract numeric/alphanumeric code from INS 330, E330, E-330, or (330)."""
    match = re.search(
        r"\b(?:ins|e)\s*[-]?\s*(\d{3,4}[a-z]?)\b", text, flags=re.IGNORECASE
    )
    if match:
        return match.group(1).lower()
    paren_match = re.search(
        r"\(\s*(\d{3,4}[a-z]?)\s*(?!g\b|mg\b|ml\b|%|kcal\b)\)",
        text,
        flags=re.IGNORECASE,
    )
    if paren_match:
        return paren_match.group(1).lower()
    return None


def normalize_single_ingredient(raw_token: str) -> Dict[str, Any]:
    """Normalize a single ingredient token while preserving original label wording."""
    by_alias, by_code = _build_lookup_index()
    cleaned = _clean_for_matching(raw_token)
    code = _extract_ins_or_e_code(raw_token)

    matched_item: Optional[Dict[str, Any]] = None

    # 1. Exact cleaned alias match
    if cleaned in by_alias:
        matched_item = by_alias[cleaned]

    # 2. Match by INS / E-number
    if matched_item is None and code and code in by_code:
        matched_item = by_code[code]

    # 3. Match without parenthetical qualifiers (e.g. "wheat flour (enriched)")
    if matched_item is None:
        base_only = re.sub(r"\([^)]*\)", "", cleaned).strip()
        if base_only in by_alias:
            matched_item = by_alias[base_only]

    # 4. Substring match on longer aliases (>= 5 chars) to catch phrases like "contains refined palm oil"
    if matched_item is None:
        for alias, item in sorted(by_alias.items(), key=lambda kv: len(kv[0]), reverse=True):
            if len(alias) >= 5 and re.search(rf"\b{re.escape(alias)}\b", cleaned):
                matched_item = item
                break

    if matched_item is not None:
        return {
            "original_text": raw_token,
            "normalized_name": matched_item["canonical_name"],
            "ins_e_number": matched_item.get("ins_e_number"),
            "known": True,
            "categories": list(matched_item.get("categories", [])),
            "function_explanation": matched_item["function_explanation"],
            "regulatory_status": matched_item["regulatory_status"],
            "regulatory_note": matched_item["regulatory_note"],
            "nova_marker": matched_item.get("nova_marker"),
            "dietary_flags": dict(matched_item.get("dietary", {})),
            "source": matched_item.get("source"),
        }

    # Unknown ingredient: never assume harmful
    display_name = re.sub(r"\s+", " ", raw_token).strip()
    inferred_code = f"INS/E {code.upper()}" if code else None
    return {
        "original_text": raw_token,
        "normalized_name": display_name,
        "ins_e_number": inferred_code,
        "known": False,
        "categories": ["Unclassified"],
        "function_explanation": (
            "Ingredient is not yet in the curated NutriTrace reference dataset; "
            "functional role cannot be confirmed automatically."
        ),
        "regulatory_status": "Insufficient evidence",
        "regulatory_note": (
            "No curated regulatory entry matched. Absence from the local reference "
            "does not imply the ingredient is unsafe."
        ),
        "nova_marker": None,
        "dietary_flags": {"vegetarian": None, "vegan": None, "gluten_source": None},
        "source": None,
    }


def normalize_ingredients_list(raw_text: Optional[str]) -> List[Dict[str, Any]]:
    """Parse and normalize a raw ingredient declaration string."""
    tokens = split_ingredient_text(raw_text)
    return [normalize_single_ingredient(tok) for tok in tokens]
