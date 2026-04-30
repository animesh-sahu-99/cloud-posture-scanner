from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    aws_endpoint_url: str | None = None
    aws_access_key_id: str = "test"
    aws_secret_access_key: str = "test"
    aws_default_region: str = "us-east-1"
    dynamodb_table_prefix: str = "posture"
    scan_on_startup: bool = True
    port: int = 8000

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
