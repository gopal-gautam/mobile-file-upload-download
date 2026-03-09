from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    upload_path: Path = Path("uploads")
    download_root_path: Path = Path("downloads")

    model_config = {"env_file": ".env"}


settings = Settings()
settings.upload_path.mkdir(parents=True, exist_ok=True)
settings.download_root_path.mkdir(parents=True, exist_ok=True)
