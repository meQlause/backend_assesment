import os
from dotenv import load_dotenv

load_dotenv()

def _require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(
            f"Required environment variable '{name}' is missing or empty. "
            "Check your .env file or container environment."
        )
    return value


MOCK_SERVER_URL: str = _require("MOCK_SERVER_URL")
DATABASE_URL: str = os.getenv("DATABASE_URL") or (
    "postgresql://{user}:{password}@{host}:{port}/{name}".format(
        user=_require("DB_USER"),
        password=_require("DB_PASSWORD"),
        host=_require("DB_HOST"),
        port=_require("DB_PORT"),
        name=_require("DB_NAME"),
    )
)
