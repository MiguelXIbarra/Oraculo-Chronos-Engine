import json
import os
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Oráculo Chronos Engine (ST IA)"
    VERSION: str = "3.0.0"
    API_PREFIX: str = "/api"
    PORT: int = 8006
    DEBUG: bool = True

    # CORS (Restringido a orígenes corporativos y entornos de desarrollo autorizados; acepta JSON o lista separada por comas)
    ALLOWED_ORIGINS: Union[List[str], str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://localhost:8006",
        "https://softwaretechnologies.com",
        "https://oraculo.softwaretechnologies.com",
        "https://softwaretech.io",
        "https://oraculo.softwaretech.io",
    ]

    # Security & Encryption
    ORACULO_JWT_SECRET: str = os.getenv("ORACULO_JWT_SECRET", "")
    ORACULO_MASTER_KEY: str = os.getenv("ORACULO_MASTER_KEY", "")

    # Optional AI Keys ($0 local AST engine runs automatically if not set)
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def _parse_allowed_origins(cls, value: Union[List[str], str]) -> List[str]:
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return ["http://localhost:3001"]
            if raw.startswith("["):
                try:
                    parsed = json.loads(raw)
                    if isinstance(parsed, list):
                        return [str(o).strip() for o in parsed if str(o).strip()]
                except Exception:
                    pass
            return [o.strip() for o in raw.split(",") if o.strip()]
        return list(value)

    model_config = SettingsConfigDict(env_file=".env", extra="allow")


settings = Settings()
