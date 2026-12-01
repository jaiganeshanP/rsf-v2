from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parent.parent
_ROOT_DIR = _BACKEND_DIR.parent


class Settings(BaseSettings):
    app_name: str = "Role Skill Framework API"
    app_version: str = "1.0.0"
    api_v1_prefix: str = "/api/v1"
    database_url: str = (
        "postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap"
    )
    jwt_secret_key: str = "change-me-in-production-use-long-random-string"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 480
    cors_origins: str = (
        "https://rsf.agentsofhr.com,"
        "http://localhost:3000,http://127.0.0.1:3000,"
        "http://localhost:3001,http://127.0.0.1:3001,"
        "http://localhost:3002,http://127.0.0.1:3002,"
        "http://localhost:8000,http://127.0.0.1:8000"
    )
    workbook_path: str = str(
        _BACKEND_DIR / "data" / "Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx"
    )
    default_geography: str = "Global"
    min_market_sample_size: int = 30
    demo_mode: bool = True
    gap_assessment_passing_score: float = Field(default=80, gt=0, le=100)

    # AI & LLM Provider Configuration
    llm_provider: str = "stub"
    ai_provider: str = ""
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-6-luna"
    openai_complex_model: str = "gpt-6.1-terra"
    openai_use_responses_api: bool = True
    ai_api_key: str = ""
    ai_base_url: str = ""
    ai_model: str = ""
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = ""
    ollama_api_key: str = "ollama-local"
    ollama_base_url: str = "http://127.0.0.1:11434/v1"
    ollama_model: str = "qwen2.5:1.5b"
    local_gguf_base_url: str = "http://127.0.0.1:11435/v1"
    local_gguf_model: str = "qwen2.5:1.5b"
    local_gguf_api_key: str = "local-gguf"
    ai_fallback_provider: str = ""
    ai_fallback_base_url: str = ""
    ai_fallback_model: str = ""
    ai_fallback_api_key: str = ""
    ai_fallback_timeout_seconds: float = Field(default=60.0, gt=0, allow_inf_nan=False)
    ai_timeout_seconds: float = Field(default=90.0, gt=0, allow_inf_nan=False)
    ai_max_retries: int = Field(default=3, ge=1)
    ai_fallback_max_retries: int | None = Field(default=None, ge=1)
    ai_circuit_breaker_failure_threshold: int = Field(default=3, ge=1)
    ai_circuit_breaker_recovery_seconds: float = Field(default=60.0, gt=0, allow_inf_nan=False)
    ai_max_tokens: int = Field(default=4096, ge=1)

    # Global Collection & Crawler Engine
    redis_url: str = "redis://localhost:6379/0"
    credential_encryption_key: str = ""
    collection_default_user_agent: str = "RoleSkillFrameworkBot/1.0 (+https://roleskillframework.local/bot)"
    default_retention_days: int = 180
    expose_reset_link_in_response: bool = False

    # Email & Notification Delivery
    smtp_host: str = ""
    smtp_port: int = 1025
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = "noreply@roleskillframework.local"
    smtp_use_tls: bool = False
    smtp_use_ssl: bool = False
    smtp_timeout_seconds: float = 10.0
    frontend_base_url: str = "http://localhost:3000"
    email_testing_mode: bool = False
    email_provider_type: str = "smtp"
    email_max_retries: int = 3
    reset_token_expire_minutes: int = 20

    # Pixel Courses API Configuration
    courses_api_base: str = Field(default="https://courses-api.pixeldemo.in/api/v1", alias="COURSES_API_BASE")
    courses_client_id: str = Field(default="", alias="COURSES_CLIENT_ID")
    courses_api_key: str = Field(default="", alias="COURSES_API_KEY")
    courses_origin: str = Field(default="http://127.0.0.1:8000", alias="COURSES_ORIGIN")
    courses_timeout_seconds: float = Field(default=15.0, alias="COURSES_TIMEOUT_SECONDS")
    courses_max_retries: int = Field(default=3, alias="COURSES_MAX_RETRIES")
    courses_max_batch_size: int = Field(default=500, alias="COURSES_MAX_BATCH_SIZE")

    model_config = SettingsConfigDict(
        env_file=(
            str(_ROOT_DIR / ".env"),
            str(_BACKEND_DIR / ".env"),
        ),
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
