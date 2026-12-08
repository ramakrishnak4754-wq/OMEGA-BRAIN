from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    mongodb_uri: str = ""
    database_name: str = "atmon_science_lab"
    google_search_api_key: str = ""
    google_search_engine_id: str = ""
    youtube_api_key: str = ""
    sketchfab_api_key: str = ""
    ai_provider_api_key: str = ""
    frontend_url: str = "http://localhost:5173"
    crawler_enabled: bool = True
    crawler_timeout_seconds: int = 10
    crawler_max_concurrency: int = 3
    search_cache_ttl_seconds: int = 3600
    wikipedia_enabled: bool = True
    nasa_enabled: bool = True
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

settings = Settings()
