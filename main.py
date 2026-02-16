from __future__ import annotations
from utils.path_utils import load_env

load_env()

import os
import sys
import logging
from pathlib import Path
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.router import router as api_router

# ✅ 추가: 전역 client 주입용
from services.fupsheet import fupsheet_service
from services.fupsheet import fupsheet_service_into

from utils.gemini_client import GeminiClientProvider
from utils.hcb_initializer import initialize_gemini_clients, initialize_oracle_client

# --------------------------------------------------------------------------------------
# Environment & Path
# --------------------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


# --------------------------------------------------------------------------------------
# Logging
# --------------------------------------------------------------------------------------
def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    logging.getLogger("watchfiles").setLevel(logging.WARNING)


# --------------------------------------------------------------------------------------
# Lifespan (startup/shutdown)
# --------------------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(_: FastAPI):
    logging.info("🚀 FastAPI Lifespan startup: initializing HCB AI Services")
    gc1, gc2 = initialize_gemini_clients()
    fupsheet_service.initialize_fupsheet_model()
    fupsheet_service_into.initialize_fupsheet_into_model()
    if not (gc1 and gc2):
        logging.error(
            "❌ One or more gemini client failed to initialize. Service may be degraded."
        )
    oc = initialize_oracle_client()
    if not oc:
        logging.error(
            "❌ One or more oracle client failed to initialize. Service may be degraded."
        )
    yield
    logging.info("🧹 FastAPI Lifespan shutdown: done")


# --------------------------------------------------------------------------------------
# App Factory
# --------------------------------------------------------------------------------------
def create_app() -> FastAPI:
    configure_logging()

    app = FastAPI(
        title="HDE AI Service API(고압차단기)",
        description="HD현대일렉트릭(고압차단기) 생성형 AI 기반 서비스 API",
        version="1.0.0",
        root_path="/hdehcb-backend",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix="/api/v1")

    @app.get("/health", tags=["health"])
    async def healthcheck() -> dict:
        deps = {
            "gemini_sdk": (
                "available" if GeminiClientProvider.is_available() else "missing"
            ),
            "fupsheet_client": (
                "ready"
                if GeminiClientProvider.is_initialized("hcb_fupsheet")
                else "not_initialized"
            ),
            "fupsheet_into_client": (
                "ready"
                if GeminiClientProvider.is_initialized("hcb_fupsheet_into")
                else "not_initialized"
            ),
        }
        return {
            "status": "ok",
            "message": "FastAPI 서버가 5005번 포트에서 실행 중입니다.",
            "dependencies": deps,
        }

    # (선택) root_path 환경에서 직접 /hdehcb-backend/health로 들어오는 경우도 커버하고 싶으면:
    @app.get("/hdehcb-backend/health")
    async def healthcheck_with_prefix() -> dict:
        return await healthcheck()

    return app


app = create_app()


# --------------------------------------------------------------------------------------
# Local Entrypoint
# --------------------------------------------------------------------------------------
if __name__ == "__main__":
    print(
        "🚀 HD현대일렉트릭 생성형 AI 기반 서비스(고압차단기) API 서버를 시작합니다..."
    )
    print("   - 접속 주소: http://127.0.0.1:5005")
    print("   - API 문서: http://127.0.0.1:5005/docs")
    print("   - FastAPI Swagger: http://node.hd-aic.com:32293/docs")

    reload_excludes = [
        "install/Noto_Sans_KR/static/*",
        "install/Noto_Sans_KR/**",
        "sevices/fupsheet/zip_archive/**",
        "sevices/fupsheet/tmp/**",
        ".venv/**",
        "__pycache__/**",
        "*.log",
        "*.pdf",
        "*.zip",
    ]

    uvicorn.run(
        "hcb_api_main:app",
        host="0.0.0.0",
        port=5005,
        reload=True,
        reload_excludes=reload_excludes,
    )
