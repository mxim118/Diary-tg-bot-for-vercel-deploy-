from pydantic_settings import BaseSettings, SettingsConfigDict
# from pydantic import BaseModel

class SETTINGS(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="APP__",
    )
    bot_token: str
    webhook_secret: str



Settings = SETTINGS()
