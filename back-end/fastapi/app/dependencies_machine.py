"""Dependencies for machine-to-machine API authentication."""
from fastapi import Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.machine_api_keys import verify_machine_api_key


def require_machine_scope(*required_scopes: str):
    if not required_scopes:
        raise ValueError("At least one machine scope must be required.")

    async def guard(
        request: Request, db: AsyncSession = Depends(get_db)
    ) -> dict:
        authorization = request.headers.get("authorization", "")
        scheme, separator, credential = authorization.partition(" ")
        if scheme.lower() != "bearer" or not separator or not credential:
            raise HTTPException(
                401, detail=("UNAUTHORIZED", "A valid machine credential is required.")
            )

        principal = await verify_machine_api_key(db, credential)
        if principal is None:
            raise HTTPException(
                401, detail=("UNAUTHORIZED", "A valid machine credential is required.")
            )
        if not set(required_scopes).issubset(principal["scopes"]):
            raise HTTPException(
                403,
                detail=("FORBIDDEN", "The machine credential does not grant the required scope."),
            )
        return principal

    return guard
