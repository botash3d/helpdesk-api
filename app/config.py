from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    #Application 
    APP_NAME:str ="HelpDesk API"
    APP_VERSION:str = "1.0.0"
    DEBUG:bool=False

    #Database
    DATABASE_URL:str 

    #Authentication
    SECRET_KEY:str
    ALGORITHM:str="HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES:int=30
    REFRESH_TOKEN_TTL_DAYS:int=7

    #Environment Configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    ) 

settings=Settings()