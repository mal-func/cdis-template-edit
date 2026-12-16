"""Machine API key lifecycle primitives.

Raw credentials are returned only by create_machine_api_key; the database stores
only a SHA-256 digest. Human session cookies/JWTs are deliberately not accepted.
"""
from datetime import datetime, timezone
from hashlib import sha256
import hmac
import secrets
import re
from uuid import uuid4

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import MachineApiKey

KEY_PREFIX = "cdis_live_"


def _digest(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


def _normalize_scopes(scopes: list[str]) -> list[str]:
    normalized = sorted({scope.strip() for scope in scopes})
    if not normalized or any(
        re.fullmatch(r"[a-z][a-z0-9:_-]{0,99}", scope) is None
        for scope in normalized
    ):
        raise ValueError("At least one valid machine API key scope is required.")
    return normalized


async def create_machine_api_key(
    db: AsyncSession, *, name: str, scopes: list[str], expires_at: datetime | None = None
) -> dict:
    clean_name = name.strip()
    if not clean_name or len(clean_name) > 100:
        raise ValueError("Machine API key name must be 1–100 characters.")
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if expires_at is not None:
        if expires_at.tzinfo is not None:
            expires_at = expires_at.astimezone(timezone.utc).replace(tzinfo=None)
        if expires_at <= now:
            raise ValueError("Expiry must be in the future.")

    raw_key = KEY_PREFIX + secrets.token_urlsafe(32)
    prefix = raw_key[:20]
    record = MachineApiKey(
        id=str(uuid4()), name=clean_name, key_prefix=prefix,
        secret_hash=_digest(raw_key), scopes=_normalize_scopes(scopes),
        expires_at=expires_at,
    )
    db.add(record)
    await db.commit()
    return {
        "id": record.id, "name": record.name, "key": raw_key,
        "keyPrefix": record.key_prefix, "scopes": record.scopes,
        "expiresAt": record.expires_at.isoformat() if record.expires_at else None,
    }


async def verify_machine_api_key(db: AsyncSession, raw_key: str) -> dict | None:
    if not raw_key.startswith(KEY_PREFIX) or len(raw_key) > 128:
        return None
    prefix = raw_key[:20]
    record = await db.scalar(select(MachineApiKey).where(MachineApiKey.key_prefix == prefix))
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if record is None or record.revoked_at is not None:
        return None
    if record.expires_at is not None and record.expires_at <= now:
        return None
    if not hmac.compare_digest(_digest(raw_key), record.secret_hash):
        return None

    record.last_used_at = now
    await db.commit()
    return {"id": record.id, "name": record.name, "scopes": record.scopes}


async def list_machine_api_keys(db: AsyncSession) -> list[dict]:
    rows = await db.scalars(
        select(MachineApiKey).order_by(MachineApiKey.created_at.desc())
    )
    return [
        {
            "id": row.id, "name": row.name, "keyPrefix": row.key_prefix,
            "scopes": row.scopes, "expiresAt": row.expires_at.isoformat() if row.expires_at else None,
            "revokedAt": row.revoked_at.isoformat() if row.revoked_at else None,
            "lastUsedAt": row.last_used_at.isoformat() if row.last_used_at else None,
            "createdAt": row.created_at.isoformat() if row.created_at else None,
        }
        for row in rows
    ]


async def revoke_machine_api_key(db: AsyncSession, key_id: str) -> None:
    await db.execute(
        update(MachineApiKey)
        .where(MachineApiKey.id == key_id, MachineApiKey.revoked_at.is_(None))
        .values(revoked_at=datetime.now(timezone.utc).replace(tzinfo=None))
    )
    await db.commit()
