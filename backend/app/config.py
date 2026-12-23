from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "dev"
    database_url: str = "postgresql://cyberyurist:change-me@localhost:5432/cyberyurist"
    llm_base_url: str = "http://localhost:8080"


settings = Settings()
