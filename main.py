from __future__ import annotations

from app_fortune_telling.utils.env import load_env, resolve_credentials_path

load_env()
resolve_credentials_path()

import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app_fortune_telling.core.logging import configure_logging
from app_fortune_telling.core.config import get_settings
from app_fortune_telling.clients.gemini import GeminiClientProvider, GeminiConfig
from app_fortune_telling.api.router import router as api_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    logging.info("startup: initializing gemini client for fortune")
    GeminiClientProvider.initialize(
        GeminiConfig(
            project_id=settings.gcp_project_id,
            location=settings.gcp_location,
            model_name=settings.gemini_model_name,
        ),
        key="fortune",
    )
    yield
    logging.info("shutdown: done")


def create_app() -> FastAPI:
    configure_logging()
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        lifespan=lifespan,
    )

    origins = ["*"] if settings.cors_origins.strip() == "*" else [o.strip() for o in settings.cors_origins.split(",")]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()


if __name__ == "__main__":
    settings = get_settings()
    uvicorn.run(
        "app_fortune_telling.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
    )
