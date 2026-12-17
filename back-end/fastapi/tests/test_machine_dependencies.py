from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import HTTPException

from app.dependencies_machine import require_machine_scope


@pytest.mark.asyncio
async def test_machine_dependency_requires_bearer_header_not_browser_cookie():
    request = MagicMock()
    request.headers = {}
    request.cookies = {"access_token": "human-session-token"}
    guard = require_machine_scope("reports:read")

    with pytest.raises(HTTPException) as error:
        await guard(request, MagicMock())
    assert error.value.status_code == 401


@pytest.mark.asyncio
async def test_machine_dependency_checks_scope_and_returns_machine_principal(monkeypatch):
    import app.dependencies_machine as dependencies

    verify = AsyncMock(return_value={
        "id": "key-1", "name": "reports", "scopes": ["reports:read"]
    })
    monkeypatch.setattr(dependencies, "verify_machine_api_key", verify)
    request = MagicMock()
    request.headers = {"authorization": "Bearer cdis_live_secret"}

    result = await require_machine_scope("reports:read")(request, MagicMock())
    assert result["id"] == "key-1"
    verify.assert_awaited_once()


@pytest.mark.asyncio
async def test_machine_dependency_rejects_missing_scope(monkeypatch):
    import app.dependencies_machine as dependencies

    monkeypatch.setattr(
        dependencies, "verify_machine_api_key",
        AsyncMock(return_value={"id": "key-1", "name": "reports", "scopes": ["reports:read"]}),
    )
    request = MagicMock()
    request.headers = {"authorization": "Bearer cdis_live_secret"}

    with pytest.raises(HTTPException) as error:
        await require_machine_scope("reports:write")(request, MagicMock())
    assert error.value.status_code == 403


def test_machine_rate_key_uses_hashed_prefix_not_raw_secret():
    from hashlib import sha256
    from app.limiting import machine_rate_key

    request = MagicMock()
    request.headers = {"authorization": "Bearer cdis_live_12345678901234567890-secret"}
    key = machine_rate_key(request)
    assert key == "machine:" + sha256(b"cdis_live_1234567890").hexdigest()
    assert "secret" not in key

@pytest.mark.asyncio
@pytest.mark.parametrize(
    "authorization",
    [None, "Basic abc", "Bearer", "Bearer "],
)
async def test_machine_dependency_rejects_missing_or_malformed_bearer(monkeypatch, authorization):
    import app.dependencies_machine as dependencies

    verify = AsyncMock()
    monkeypatch.setattr(dependencies, "verify_machine_api_key", verify)
    request = MagicMock()
    request.headers = {} if authorization is None else {"authorization": authorization}
    request.cookies = {"access_token": "human-session-token"}

    with pytest.raises(HTTPException) as error:
        await require_machine_scope("reports:read")(request, MagicMock())

    assert error.value.status_code == 401
    verify.assert_not_awaited()


@pytest.mark.asyncio
async def test_machine_dependency_rejects_unknown_bearer_key(monkeypatch):
    import app.dependencies_machine as dependencies

    verify = AsyncMock(return_value=None)
    monkeypatch.setattr(dependencies, "verify_machine_api_key", verify)
    request = MagicMock()
    request.headers = {"authorization": "Bearer cdis_live_unknown"}

    with pytest.raises(HTTPException) as error:
        await require_machine_scope("reports:read")(request, MagicMock())

    assert error.value.status_code == 401
    verify.assert_awaited_once()
