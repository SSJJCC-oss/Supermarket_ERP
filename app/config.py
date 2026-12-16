from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./erp.db"
    approval_limit_eur: float = 5000.0

    llm_provider: str = "local"
    local_llm_url: str = ""
    local_llm_model: str = ""
    local_llm_api_key: str = ""
    google_api_key: str = ""

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()