from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    sandbox_api_key: str = ""
    sandbox_api_secret: str = ""
    openai_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    chroma_persist_dir: str = "./chroma_db"
    log_file: str = "logs/copilot.log"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache
def get_settings() -> Settings:
    return Settings()
