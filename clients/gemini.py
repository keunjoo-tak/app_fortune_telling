from __future__ import annotations

import os
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

import vertexai
from google import genai

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class GeminiConfig:
    project_id: str
    location: str
    model_name: str
    credentials_path: Optional[str] = None


class GeminiClientProvider:
    _clients: Dict[str, object] = {}
    _vertex_inited: bool = False

    @classmethod
    def initialize(cls, config: GeminiConfig, key: str = "default") -> object:
        if key in cls._clients:
            return cls._clients[key]

        credentials_path = config.credentials_path or os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        if credentials_path:
            cred = Path(credentials_path)
            if not cred.exists():
                raise FileNotFoundError(f"Google credentials not found: {cred}")
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)

        if not cls._vertex_inited:
            vertexai.init(project=config.project_id, location=config.location)
            cls._vertex_inited = True

        client = genai.Client(vertexai=True, project=config.project_id, location=config.location)
        cls._clients[key] = client

        logger.info("Gemini client initialized. key=%s project=%s location=%s", key, config.project_id, config.location)
        return client

    @classmethod
    def get_client(cls, key: str = "default") -> object:
        if key not in cls._clients:
            raise RuntimeError(f"Gemini client not initialized: key={key}")
        return cls._clients[key]
