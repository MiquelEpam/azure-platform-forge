from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    log_level: str = "info"
    otel_service_name: str = "demo-api"
    otel_traces_exporter: str = "none"

    model_config = SettingsConfigDict(env_prefix="", case_sensitive=False)


settings = Settings()
