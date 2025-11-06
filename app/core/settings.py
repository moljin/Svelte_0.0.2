import os
from functools import lru_cache
from urllib.parse import quote_plus
from typing import List, Optional

from pydantic import Field, AliasChoices, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    APP_ENV: str = "development"  # 실제 분기는 get_settings에서 처리
    # 앱 메타 정보 (환경변수로 언제든 override 가능)
    APP_NAME: str = "Svelte_FastAPI"
    APP_VERSION: str = "0.0.2"
    APP_DESCRIPTION: str = "FastAPI_Svelte을 이용한 프로젝트 개발"

    # 기존 .env의 DEBUG_TRUE를 유지하면서 일반적인 DEBUG도 허용
    DEBUG: bool = Field(default=False, validation_alias=AliasChoices("DEBUG", "DEBUG_TRUE"))

    # 기본값은 두지 않고 .env에서 읽히도록 둡니다.
    DB_TYPE: str
    DB_DRIVER: str
    DB_NAME: str
    DB_HOST: str
    DB_PORT: str
    DB_USER: str
    DB_PASSWORD: str

    SECRET_KEY: Optional[str] = None
    # ORIGINS: list = ORIGINS
    # ORIGINS: List[str] = []
    ORIGINS: List[str] = Field(default_factory=list)


class DevSettings(Settings):
    # APP_DESCRIPTION: str = '<a href="https://naver.com"><button>임시 버튼</button></a>'
    # html 코드로 넣을 때는 여기에다 직접 해라. .env파일에 넣으면 string이 적용되지 않는다.
    APP_NAME: str = Field(..., validation_alias="APP_NAME")
    APP_VERSION: str = Field(..., validation_alias="APP_VERSION")
    APP_DESCRIPTION: str = Field(..., validation_alias="APP_DESCRIPTION")

    # DEV 접두사가 붙은 환경변수와 매핑
    ORIGINS: str = Field(..., validation_alias="DEV_ORIGINS")

    DB_NAME: str = Field(..., validation_alias="DEV_DB_NAME")
    DB_HOST: str = Field(..., validation_alias="DEV_DB_HOST")
    DB_PORT: str = Field(..., validation_alias="DEV_DB_PORT")
    DB_USER: str = Field(..., validation_alias="DEV_DB_USER")
    DB_PASSWORD: str = Field(..., validation_alias="DEV_DB_PASSWORD")


class ProdSettings(Settings):
    # APP_DESCRIPTION: str = '<a href="https://naver.com"><button>임시 버튼</button></a>'
    # html 코드로 넣을 때는 여기에다 직접 해라. .env파일에 넣으면 string이 적용되지 않는다.

    # PROD 접두사가 붙은 환경변수와 매핑
    ORIGINS: str = Field(..., validation_alias="PROD_ORIGINS")

    DB_NAME: str = Field(..., validation_alias="PROD_DB_NAME")
    DB_HOST: str = Field(..., validation_alias="PROD_DB_HOST")
    DB_PORT: str = Field(..., validation_alias="PROD_DB_PORT")
    DB_USER: str = Field(..., validation_alias="PROD_DB_USER")
    DB_PASSWORD: str = Field(..., validation_alias="PROD_DB_PASSWORD")

    # 운영에서는 SECRET_KEY 필수
    @model_validator(mode="after")
    def ensure_secret_key(self):
        if not self.SECRET_KEY or len(self.SECRET_KEY) < 16:
            raise ValueError("In production, SECRET_KEY must be set and sufficiently long.")
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    print("1. get_settings... Only One")
    # model_config의 env_file 설정만으로도 충분하지만, 아래 호출이 있어도 문제는 없습니다.
    try:
        from dotenv import load_dotenv
        load_dotenv(".env", override=False, encoding="utf-8")
    except Exception as e:
        print(f"load_dotenv error: {e}")
        # python-dotenv 미설치 등인 경우에도 설정 로딩은 pydantic-settings가 처리하므로 무시 가능
        pass

    app_env = os.getenv("APP_ENV", "development").strip().lower()
    if app_env == "production":
        return ProdSettings()
    return DevSettings()

CONFIG = get_settings()

