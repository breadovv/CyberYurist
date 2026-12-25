from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=REPO_ROOT / ".env", extra="ignore")

    app_env: str = "dev"
    database_url: str = "postgresql://cyberyurist:change-me@localhost:5432/cyberyurist"
    llm_base_url: str = "http://localhost:8080"
    corpus_source: str = "files"  # "files" (jsonl) or "db" (PostgreSQL)
    corpus_packages_dir: Path = REPO_ROOT / "corpus" / "packages"


settings = Settings()
