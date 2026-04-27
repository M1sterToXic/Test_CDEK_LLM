from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openrouter_api_key: str = Field(default="", validation_alias="OPENROUTER_API_KEY")
    openrouter_model: str = Field(
        default="google/gemma-4-31b-it:free", validation_alias="OPENROUTER_MODEL"
    )
    openrouter_base_url: str = Field(
        default="https://openrouter.ai/api/v1", validation_alias="OPENROUTER_BASE_URL"
    )
    llm_temperature: float = Field(default=0.0, validation_alias="LLM_TEMPERATURE")
    request_timeout: int = Field(default=60, validation_alias="REQUEST_TIMEOUT")
    retriever_top_k: int = Field(default=3, validation_alias="RETRIEVER_TOP_K")
    use_stub_llm: bool = Field(default=False, validation_alias="USE_STUB_LLM")
    data_dir: str = Field(default="data", validation_alias="DATA_DIR")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def data_path(self) -> Path:
        return Path(self.data_dir)


@lru_cache
def get_settings() -> Settings:
    return Settings()
