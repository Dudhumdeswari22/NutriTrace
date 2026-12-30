"""Environmental and packaging assessment using only source-supported data."""

from app.models.product import FoodProduct
from app.schemas.analysis import EnvironmentalAssessmentResponse


def analyze_environment(product: FoodProduct) -> EnvironmentalAssessmentResponse:
    """Assess packaging material and recyclability without inventing carbon scores."""
    has_type = bool(product.packaging_type)
    has_material = bool(product.packaging_material)
    has_recycling = bool(product.recyclability_info)

    if has_type and has_material and has_recycling:
        recyclability_status = "available"
        limitations = (
            "Packaging metadata is source-reported. Recyclability does not imply low lifecycle "
            "environmental impact; quantitative carbon footprint and sustainability scores are unavailable."
        )
    elif has_type or has_material or has_recycling:
        recyclability_status = "partial"
        limitations = (
            "Only partial packaging metadata was provided by the source. Recyclability alone does not "
            "measure overall environmental impact, and carbon footprint data is unavailable."
        )
    else:
        recyclability_status = "unavailable"
        limitations = (
            "Packaging type, material, and recyclability data are unavailable from the source. "
            "Carbon footprint is not available."
        )

    return EnvironmentalAssessmentResponse(
        product_id=product.id,
        packaging_type=product.packaging_type,
        packaging_material=product.packaging_material,
        recyclability_info=product.recyclability_info,
        recyclability_status=recyclability_status,
        carbon_footprint_status="Not available",
        data_source=product.data_source,
        limitations=limitations,
    )
