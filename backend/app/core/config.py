import os
from typing import Literal
from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

MIN_SECRET_LENGTH = 32
PLACEHOLDER_SECRETS = (
    "REPLACE_WITH_A_LONG_RANDOM_SECRET",
    "it_talent_ai_secret_key_development_2026_super_secure",
)


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    AI_MODE: Literal["mock", "real"] = "mock"
    AI_API_KEY: str = ""
    AI_MODEL: str = "claude-sonnet-5-5"
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @field_validator("AI_MODE", mode="before")
    @classmethod
    def lower_ai_mode(cls, value):
        return str(value).strip().lower()

    @model_validator(mode="after")
    def check_secrets(self):
        if len(self.JWT_SECRET_KEY) < MIN_SECRET_LENGTH or self.JWT_SECRET_KEY in PLACEHOLDER_SECRETS:
            raise ValueError('JWT_SECRET_KEY phải dài tối thiểu 32 ký tự và không dùng giá trị mẫu. Tạo bằng: python -c "import secrets; print(secrets.token_urlsafe(48))"')
        if self.AI_MODE == "real" and not self.AI_API_KEY:
            raise ValueError("AI_MODE=real cần cấu hình AI_API_KEY")
        return self


settings = Settings()
