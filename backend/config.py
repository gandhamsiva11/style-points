"""Configuration loader for STYLE POINT."""

from __future__ import annotations

import os
import secrets
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATABASE_DIR = BASE_DIR / "database"


def _load_dotenv(dotenv_path: Path) -> None:
    if not dotenv_path.is_file():
        return
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def _load_or_create_secret(secret_file: Path) -> str:
    env_secret = os.environ.get("APP_SECRET", "").strip()
    if env_secret:
        return env_secret
    secret_file.parent.mkdir(parents=True, exist_ok=True)
    if secret_file.is_file():
        existing = secret_file.read_text(encoding="utf-8").strip()
        if len(existing) >= 32:
            return existing
    generated = secrets.token_hex(32)
    secret_file.write_text(generated, encoding="utf-8")
    return generated


@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    db_engine: str
    sqlite_path: Path
    mysql_host: str
    mysql_port: int
    mysql_user: str
    mysql_password: str
    mysql_database: str
    app_secret: str
    cookie_secure: bool
    trust_proxy: bool = False
    gemini_api_key: str = ""
    gemini_model: str = "gemini-helium"
    session_ttl_hours: int = 72
    max_body_bytes: int = 65536


def load_settings(
    *,
    sqlite_path_override: Path | None = None,
    db_engine_override: str | None = None,
) -> Settings:
    _load_dotenv(BASE_DIR / ".env")
    secret_file = DATABASE_DIR / ".secret_key"
    raw_sqlite = os.environ.get("SQLITE_PATH", "database/style_point.db")
    sqlite_path = sqlite_path_override or (
        Path(raw_sqlite) if Path(raw_sqlite).is_absolute() else (BASE_DIR / raw_sqlite)
    )
    engine = (db_engine_override or os.environ.get("DB_ENGINE", "sqlite")).strip().lower()
    if engine not in {"mysql", "sqlite"}:
        engine = "sqlite"

    port_raw = os.environ.get("PORT", "8000")
    try:
        port = int(port_raw)
    except ValueError:
        port = 8000

    mysql_port_raw = os.environ.get("MYSQL_PORT", "3306")
    try:
        mysql_port = int(mysql_port_raw)
    except ValueError:
        mysql_port = 3306

    return Settings(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=port,
        db_engine=engine,
        sqlite_path=sqlite_path,
        mysql_host=os.environ.get("MYSQL_HOST", "127.0.0.1"),
        mysql_port=mysql_port,
        mysql_user=os.environ.get("MYSQL_USER", "style_point_user"),
        mysql_password=os.environ.get("MYSQL_PASSWORD", ""),
        mysql_database=os.environ.get("MYSQL_DATABASE", "style_point"),
        app_secret=_load_or_create_secret(secret_file),
        cookie_secure=os.environ.get("COOKIE_SECURE", "false").lower() == "true",
        trust_proxy=os.environ.get("TRUST_PROXY", "false").lower() == "true",
        gemini_api_key=os.environ.get("GEMINI_API_KEY", "").strip(),
        gemini_model=(os.environ.get("GEMINI_MODEL", "gemini-helium").strip() or "gemini-helium"),
    )
