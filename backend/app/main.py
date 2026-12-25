"""Creates the API. Run locally with: uvicorn app.main:app --reload"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import admin, analysis, public
from app.core.config import get_settings
from app.core.errors import install_error_handlers
from app.core.middleware import BodySizeLimit, SecurityHeaders
from app.engine.pipeline import ENGINE_VERSION
from app.schemas.api import ErrorResponse


def create_app() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    app = FastAPI(
        title="Scam Shield API",
        version=ENGINE_VERSION,
        description=(
            "Explains the warning signs in a message, link or QR code. Submitted text is never stored "
            "or logged unless the user agrees to share it, and links are never opened."
        ),
        responses={422: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
    )
    install_error_handlers(app)
    # The last middleware added runs first.
    app.add_middleware(BodySizeLimit)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_settings().origins,
        allow_credentials=False,  # admin cookies never travel cross-site
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
        max_age=3600,
    )
    app.add_middleware(SecurityHeaders)
    for router in (analysis.router, public.router, admin.router):
        app.include_router(router, prefix="/api/v1")
    return app


app = create_app()
