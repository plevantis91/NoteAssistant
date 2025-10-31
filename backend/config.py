from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
	openai_api_key: str
	storage_dir: str = "storage"
	cors_origins: str = ""

	class Config:
		env_file = ".env"
		env_file_encoding = "utf-8"

	def get_cors_origins_list(self) -> List[str]:
		if not self.cors_origins:
			return []
		return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

settings = Settings()
