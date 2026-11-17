from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str

    pte_version: str

    docker_cred: str

    github_client_id: str

    github_client_secret: str


settings = Settings()  # type: ignore[call-arg] # Loaded from .env file
