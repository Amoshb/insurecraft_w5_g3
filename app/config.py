"""Database settings for the claims dashboard."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values


@dataclass(frozen=True)
class Settings:
    source_db_url: str = field(repr=False)
    target_schema: str
    claims_table: str


def get_settings() -> Settings:
    local = dotenv_values(Path(__file__).resolve().parents[1] / ".env")

    def read(*keys: str, default: str = "") -> str:
        for values in (local, os.environ):
            for key in keys:
                if key in values and values[key] is not None:
                    return values[key] or default
        return default

    return Settings(
        source_db_url=read("SOURCE_DB_URL", "DATABASE_URL", "TARGET_DB_URL"),
        target_schema=read("TARGET_SCHEMA", "DB_SCHEMA", default="w5_g3"),
        claims_table=read("DB_SOURCE", default="claims_summary"),
    )
