from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_env() -> None:
    """
    우선순위:
    1) ENV_FILE 지정
    2) 프로젝트 루트 .env
    3) 현재 작업 디렉토리 .env
    """
    env_file = os.getenv("ENV_FILE")
    if env_file and Path(env_file).exists():
        load_dotenv(env_file, override=True)
        return

    root_env = project_root() / ".env"
    if root_env.exists():
        load_dotenv(root_env, override=True)
        return

    cwd_env = Path.cwd() / ".env"
    if cwd_env.exists():
        load_dotenv(cwd_env, override=True)


def resolve_credentials_path() -> None:
    p = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if not p:
        return
    path = Path(p)
    if not path.is_absolute():
        path = project_root() / path
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(path)
