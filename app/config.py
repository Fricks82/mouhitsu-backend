from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env')

    database_url: str

    supabase_url: str
    supabase_service_role_key: str
    supabase_storage_bucket: str = 'works'


settings = Settings()
