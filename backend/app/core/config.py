"""Application configuration using pydantic-settings."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database
    database_url: str = "postgresql://policylens:policylens_dev@localhost:5432/policylens"
    postgres_user: str = "policylens"
    postgres_password: str = "policylens_dev"
    postgres_db: str = "policylens"
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    # Qdrant
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection_name: str = "clauses"

    # Models
    embedding_model: str = "intfloat/e5-large-v2"
    nli_model: str = "cross-encoder/nli-deberta-v3-large"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "mistral:7b-instruct"

    # OpenAI
    openai_api_key: str = ""

    # MLflow
    mlflow_tracking_uri: str = "./experiments/mlflow"

    # App
    app_env: str = "development"
    log_level: str = "INFO"


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
