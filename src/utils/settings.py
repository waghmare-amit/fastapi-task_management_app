from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DB_CONNECTION : str
    SECRET_KEY : str
    ALGORITHM : str
    EXP_TIME : int
    REFRESH_EXP_TIME : int = 7
    TEST_DB_CONNECTION : str | None = None
    MAIL_USERNAME : str | None = None
    MAIL_PASSWORD : str | None = None
    MAIL_FROM : str | None = None
    MAIL_SERVER : str | None = None
    MAIL_PORT : int = 465

settings = Settings()