from pathlib import Path

from pydantic_settings import BaseSettings

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_env: str = "dev"
    database_url: str = "postgresql://cyberyurist:change-me@localhost:5432/cyberyurist"
    llm_base_url: str = "http://localhost:8080"
    corpus_packages_dir: Path = REPO_ROOT / "corpus" / "packages"


settings = Settings()
