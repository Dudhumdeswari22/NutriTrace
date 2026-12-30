"""FastAPI application entry point for NutriTrace."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import analysis, auth, health, history, labels, products
from app.core.config import get_settings
from app.db.session import init_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize database metadata on startup in development."""
    settings = get_settings()
    if settings.app_env == "development":
        try:
            init_db()
        except Exception:
            # Allow app startup even if PostgreSQL is not running yet; /health reports status.
            pass
    yield


def create_app() -> FastAPI:
    """Construct and configure the NutriTrace FastAPI application."""
    settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description=(
            "Explainable and evidence-grounded API for food product analysis, "
            "personalized dietary suitability, and environmental packaging information."
        ),
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(health.router, prefix=settings.api_v1_prefix)
    application.include_router(auth.router, prefix=settings.api_v1_prefix)
    application.include_router(products.router, prefix=settings.api_v1_prefix)
    application.include_router(analysis.router, prefix=settings.api_v1_prefix)
    application.include_router(labels.router, prefix=settings.api_v1_prefix)
    application.include_router(history.router, prefix=settings.api_v1_prefix)

    return application


app = create_app()
