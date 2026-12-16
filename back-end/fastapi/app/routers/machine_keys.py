from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import require_csrf, require_permission
from app.models import User
from app.responses import success
from app.schemas import MachineApiKeyCreateRequest
from app.services.machine_api_keys import (
    create_machine_api_key,
    list_machine_api_keys,
    revoke_machine_api_key,
)

router = APIRouter(prefix="/machine-keys", tags=["machine authentication"])


@router.get("")
async def list_keys(
    _actor: User = Depends(require_permission("roles:manage")),
    db: AsyncSession = Depends(get_db),
):
    return success({"keys": await list_machine_api_keys(db)})


@router.post("")
async def create_key(
    payload: MachineApiKeyCreateRequest,
    _actor: User = Depends(require_permission("roles:manage")),
    _csrf: None = Depends(require_csrf),
    db: AsyncSession = Depends(get_db),
):
    created = await create_machine_api_key(
        db,
        name=payload.name,
        scopes=payload.scopes,
        expires_at=payload.expires_at,
    )
    # The raw secret is returned only in this response. List endpoints never expose it.
    return success(created, 201)


@router.delete("/{key_id}")
async def revoke_key(
    key_id: str,
    _actor: User = Depends(require_permission("roles:manage")),
    _csrf: None = Depends(require_csrf),
    db: AsyncSession = Depends(get_db),
):
    await revoke_machine_api_key(db, key_id)
    return success({"message": "Machine API key revoked."})
