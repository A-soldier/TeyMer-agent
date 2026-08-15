"""本地密码鉴权（bcrypt + JWT HttpOnly cookie）+ 无鉴权回退。"""

from __future__ import annotations

import datetime
import os
import secrets
import sqlite3
from pathlib import Path

import bcrypt
import jwt
from fastapi import HTTPException, Request

_ALG = "HS256"
_TOKEN_TTL = datetime.timedelta(days=7)


def _secret() -> str:
    """返回 JWT 签名密钥：优先用 AUTH_JWT_SECRET，否则生成并持久化一个随机密钥。"""
    env = os.environ.get("AUTH_JWT_SECRET")
    if env:
        return env
    home = os.environ.get("TEYMER_HOME")
    base = Path(home) if home else Path.cwd() / ".teymer"
    secret_file = base / ".jwt_secret"
    if secret_file.exists():
        return secret_file.read_text(encoding="utf-8").strip()
    secret = secrets.token_urlsafe(48)
    secret_file.parent.mkdir(parents=True, exist_ok=True)
    secret_file.write_text(secret, encoding="utf-8")
    return secret


def auth_disabled() -> bool:
    if os.environ.get("TEYMER_AUTH_DISABLED") == "1":
        return True
    from teymer.config.app_config import get_app_config

    try:
        return not get_app_config().auth.enabled
    except Exception:
        return False


# —— 密码 ——
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:
        return False


# —— JWT ——
def create_token(user_id: str, email: str) -> str:
    payload = {"sub": user_id, "email": email, "exp": datetime.datetime.now(datetime.timezone.utc) + _TOKEN_TTL}
    return jwt.encode(payload, _secret(), algorithm=_ALG)


def decode_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, _secret(), algorithms=[_ALG])
    except jwt.PyJWTError:
        return None


# —— 用户仓库（SQLite）——
class UserRepo:
    def __init__(self, db_path: str | os.PathLike):
        self.db_path = str(db_path)
        self._init()

    def _conn(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS users ("
                "id TEXT PRIMARY KEY, email TEXT UNIQUE, password_hash TEXT, system_role TEXT, created_at TEXT)"
            )

    def create_user(self, user_id: str, email: str, password: str, role: str = "user") -> dict:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO users (id, email, password_hash, system_role, created_at) VALUES (?,?,?,?,?)",
                (user_id, email, hash_password(password), role, now),
            )
        return {"id": user_id, "email": email, "system_role": role}

    def get_by_email(self, email: str) -> dict | None:
        with self._conn() as conn:
            row = conn.execute("SELECT id, email, password_hash, system_role FROM users WHERE email=?", (email,)).fetchone()
        if row is None:
            return None
        return {"id": row[0], "email": row[1], "password_hash": row[2], "system_role": row[3]}

    def count(self) -> int:
        with self._conn() as conn:
            return conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]


def _user_db_path() -> Path:
    home = os.environ.get("TEYMER_HOME") or os.environ.get("TEYMER_HOME")
    base = Path(home) if home else Path.cwd() / ".teymer"
    return base / "auth.db"


_user_repo: UserRepo | None = None


def get_user_repo() -> UserRepo:
    global _user_repo
    if _user_repo is None:
        _user_repo = UserRepo(_user_db_path())
    return _user_repo


# —— FastAPI 依赖 ——
def get_current_user(request: Request) -> dict:
    """从 JWT cookie 解析当前用户；无鉴权模式返回默认管理员。"""
    if auth_disabled():
        return {"id": "default", "email": "default@local", "system_role": "admin"}
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="未登录")
    payload = decode_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="登录已过期")
    return {"id": payload.get("sub", "default"), "email": payload.get("email", ""), "system_role": "user"}
