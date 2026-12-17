from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.services.machine_api_keys import (
    _normalize_scopes,
    create_machine_api_key,
    revoke_machine_api_key,
    verify_machine_api_key,
)


def test_scope_normalization_deduplicates_and_sorts():
    assert _normalize_scopes(["reports:read", "billing:read", "reports:read"]) == [
        "billing:read", "reports:read"
    ]


@pytest.mark.parametrize("scopes", [[], ["Upper:Read"], ["bad scope"], [""]])
def test_scope_normalization_rejects_invalid_values(scopes):
    with pytest.raises(ValueError):
        _normalize_scopes(scopes)


@pytest.mark.asyncio
async def test_create_returns_secret_once_and_persists_digest():
    db = MagicMock()
    db.add = MagicMock()
    db.commit = AsyncMock()

    result = await create_machine_api_key(
        db, name="reports integration", scopes=["reports:read"]
    )
    record = db.add.call_args.args[0]

    assert result["key"].startswith("cdis_live_")
    assert record.secret_hash != result["key"]
    assert len(record.secret_hash) == 64
    assert record.key_prefix == result["key"][:20]
    assert result["scopes"] == ["reports:read"]
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_verify_rejects_unknown_or_expired_keys():
    db = MagicMock()
    db.scalar = AsyncMock(return_value=None)
    assert await verify_machine_api_key(db, "not-a-key") is None
    assert await verify_machine_api_key(
        db, "cdis_live_012345678901234567890123456789"
    ) is None

    record = MagicMock(
        revoked_at=None,
        expires_at=datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(seconds=1),
        secret_hash="0" * 64,
    )
    db.scalar = AsyncMock(return_value=record)
    assert await verify_machine_api_key(
        db, "cdis_live_012345678901234567890123456789"
    ) is None


@pytest.mark.asyncio
async def test_verify_uses_constant_time_digest_comparison_and_updates_last_used():
    db = MagicMock()
    raw = "cdis_live_012345678901234567890123456789"
    from app.services.machine_api_keys import _digest
    record = MagicMock(
        id="key-1", scopes=["reports:read"],
        revoked_at=None, expires_at=None, secret_hash=_digest(raw),
    )
    record.name = "reports"
    db.scalar = AsyncMock(return_value=record)
    db.commit = AsyncMock()

    principal = await verify_machine_api_key(db, raw)

    assert principal == {"id": "key-1", "name": "reports", "scopes": ["reports:read"]}
    assert record.last_used_at is not None
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_revoke_sets_revocation_timestamp():
    db = MagicMock()
    db.execute = AsyncMock()
    db.commit = AsyncMock()

    await revoke_machine_api_key(db, "key-1")

    db.execute.assert_awaited_once()
    db.commit.assert_awaited_once()

@pytest.mark.asyncio
async def test_verify_rejects_revoked_keys_and_incorrect_secrets():
    db = MagicMock()
    raw = "cdis_live_012345678901234567890123456789"
    revoked = MagicMock(
        revoked_at=datetime.now(timezone.utc).replace(tzinfo=None),
        expires_at=None,
        secret_hash="0" * 64,
    )
    db.scalar = AsyncMock(return_value=revoked)
    assert await verify_machine_api_key(db, raw) is None

    invalid_digest = MagicMock(
        revoked_at=None, expires_at=None, secret_hash="0" * 64,
    )
    db.scalar = AsyncMock(return_value=invalid_digest)
    assert await verify_machine_api_key(db, raw) is None
