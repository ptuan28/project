import os
from dataclasses import dataclass, field


@dataclass
class Settings:
    PROJECT_NAME: str = "MatchHub API"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    DATABASE_URL: str = field(
        default_factory=lambda: os.getenv("DATABASE_URL", "sqlite:///./matchhub.db")
    )
    SECRET_KEY: str = field(
        default_factory=lambda: os.getenv(
            "SECRET_KEY", "matchhub-dev-secret-change-in-production-9f8e7d6c5b4a"
        )
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = field(
        default_factory=lambda: int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480"))
    )
    CORS_ORIGINS: list[str] = field(
        default_factory=lambda: [
            o.strip()
            for o in os.getenv(
                "CORS_ORIGINS",
                "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
            ).split(",")
            if o.strip()
        ]
    )
    AUTO_SEED: bool = field(
        default_factory=lambda: os.getenv("AUTO_SEED", "true").lower() in ("1", "true", "yes")
    )
    DORM_GROUP_COMPATIBILITY_POLICY: str = field(
        default_factory=lambda: os.getenv("DORM_GROUP_COMPATIBILITY_POLICY", "clique_mutual")
    )


settings = Settings()
