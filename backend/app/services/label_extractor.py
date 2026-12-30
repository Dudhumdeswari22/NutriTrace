"""Structured food-label extractor combining product info, allergens, ingredients, and nutrition."""

import re
from typing import List, Optional

from app.schemas.label import (
    ExtractedAllergenBlock,
    ExtractedField,
    ExtractedProductInfo,
    LabelExtractionPayload,
    OCRLineBox,
)
from app.services.extraction_validator import validate_extraction
from app.services.ingredient_parser import parse_ingredients_from_ocr
from app.services.nutrition_table_parser import parse_nutrition_table

LOW_CONFIDENCE_THRESHOLD = 0.70


def _make_field(
    value: Optional[str],
    line: Optional[OCRLineBox],
) -> ExtractedField:
    if not value or line is None:
        return ExtractedField(value=None, raw_text=None, confidence=0.0, status="missing")
    status = "extracted" if line.confidence >= LOW_CONFIDENCE_THRESHOLD else "low_confidence"
    return ExtractedField(
        value=value.strip(),
        raw_text=line.text,
        confidence=line.confidence,
        status=status,
        bbox=line.bbox,
    )


def _extract_product_info(lines: List[OCRLineBox]) -> ExtractedProductInfo:
    product_name = ExtractedField()
    brand = ExtractedField()
    net_quantity = ExtractedField()
    manufacturer = ExtractedField()
    fssai_license = ExtractedField()
    barcode = ExtractedField()

    for idx, line in enumerate(lines):
        text = line.text.strip()

        if product_name.value is None:
            m_name = re.match(
                r"^(?:product\s*name|name)\s*[:\-]\s*(.+)$", text, flags=re.IGNORECASE
            )
            if m_name:
                product_name = _make_field(m_name.group(1), line)
                continue

        if brand.value is None:
            m_brand = re.match(r"^brand\s*[:\-]\s*(.+)$", text, flags=re.IGNORECASE)
            if m_brand:
                brand = _make_field(m_brand.group(1), line)
                continue

        if net_quantity.value is None:
            m_net = re.search(
                r"\b(?:net\s*(?:wt\.?|weight|quantity|qty\.?))\s*[:\-]?\s*(\d+(?:\.\d+)?\s*(?:g|kg|ml|l))\b",
                text,
                flags=re.IGNORECASE,
            )
            if m_net:
                net_quantity = _make_field(m_net.group(1), line)

        if manufacturer.value is None:
            m_mfg = re.search(
                r"\b(?:manufactured\s*by|mfg\.?\s*by|marketed\s*by)\s*[:\-]?\s*(.+)$",
                text,
                flags=re.IGNORECASE,
            )
            if m_mfg:
                manufacturer = _make_field(m_mfg.group(1), line)

        if fssai_license.value is None:
            m_fssai = re.search(
                r"(?:fssai|lic\.?\s*no\.?)\D{0,15}(\d[\d\s\-]{12,18}\d)",
                text,
                flags=re.IGNORECASE,
            )
            if m_fssai:
                digits = re.sub(r"\D", "", m_fssai.group(1))
                if len(digits) == 14:
                    fssai_license = _make_field(digits, line)
            elif "fssai" in text.lower() and idx + 1 < len(lines):
                next_digits = re.sub(r"\D", "", lines[idx + 1].text)
                if len(next_digits) == 14:
                    fssai_license = _make_field(next_digits, lines[idx + 1])

        if barcode.value is None:
            m_bc = re.search(r"(?<!\d)(\d{8}|\d{12,13})(?!\d)", text)
            if m_bc and "fssai" not in text.lower():
                barcode = _make_field(m_bc.group(1), line)

        # Fallback: first prominent non-header line as candidate product name if explicit prefix absent
        if idx == 0 and product_name.value is None and not re.search(
            r"^(?:ingredients|nutrition|fssai|net)", text, flags=re.IGNORECASE
        ):
            product_name = _make_field(text, line)

    return ExtractedProductInfo(
        product_name=product_name,
        brand=brand,
        net_quantity=net_quantity,
        manufacturer=manufacturer,
        fssai_license=fssai_license,
        barcode=barcode,
    )


def _extract_allergens(lines: List[OCRLineBox]) -> ExtractedAllergenBlock:
    contains: List[str] = []
    may_contain: List[str] = []
    raw_lines: List[str] = []
    confs: List[float] = []

    for line in lines:
        text = line.text.strip()
        m_may = re.search(r"\bmay\s+contain\s*[:\-]?\s*(.+)$", text, flags=re.IGNORECASE)
        if m_may:
            items = [x.strip(" .") for x in re.split(r"[,;/]", m_may.group(1)) if x.strip(" .")]
            may_contain.extend(items)
            raw_lines.append(text)
            confs.append(line.confidence)
            continue

        m_con = re.search(
            r"(?:allergen(?:s|\s+information)?\s*[:\-]\s*)?\bcontains\s*[:\-]?\s*(.+)$",
            text,
            flags=re.IGNORECASE,
        )
        if m_con:
            items = [x.strip(" .") for x in re.split(r"[,;/]", m_con.group(1)) if x.strip(" .")]
            contains.extend(items)
            raw_lines.append(text)
            confs.append(line.confidence)

    avg_conf = round(sum(confs) / len(confs), 4) if confs else 0.0
    return ExtractedAllergenBlock(
        contains_statements=list(dict.fromkeys(contains)),
        may_contain_statements=list(dict.fromkeys(may_contain)),
        raw_lines=raw_lines,
        confidence=avg_conf,
    )


def extract_label_structure(
    ocr_engine_name: str,
    lines: List[OCRLineBox],
) -> LabelExtractionPayload:
    """Build a versioned, confidence-annotated extraction payload from OCR lines."""
    raw_ocr_text = "\n".join(line.text for line in lines)
    product_info = _extract_product_info(lines)
    nutrition = parse_nutrition_table(lines)
    ingredients = parse_ingredients_from_ocr(lines)
    allergens = _extract_allergens(lines)

    payload = LabelExtractionPayload(
        schema_version="1.0.0",
        ocr_engine=ocr_engine_name,
        raw_ocr_text=raw_ocr_text,
        product_info=product_info,
        nutrition=nutrition,
        ingredients=ingredients,
        allergens=allergens,
        validation=validate_extraction(lines, product_info, nutrition, ingredients),
    )
    return payload
