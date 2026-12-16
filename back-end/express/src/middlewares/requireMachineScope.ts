import type { NextFunction, Request, Response } from "express";

import { ForbiddenError, UnauthorizedError } from "../errors/index.js";
import { verifyMachineApiKey } from "../services/machineApiKey.service.js";

/**
 * Authenticates a workload using only an Authorization: Bearer API key.
 * Browser session cookies are intentionally ignored so human and machine
 * identity domains cannot be interchanged.
 */
export function requireMachineScope(...requiredScopes: string[]) {
  if (requiredScopes.length === 0) throw new Error("At least one machine scope must be required.");

  return async (req: Request, _res: Response, next: NextFunction): Promise<void> => {
    const authorization = req.header("authorization");
    const match = authorization?.match(/^Bearer (\S+)$/i);
    if (!match) {
      next(new UnauthorizedError("A valid machine credential is required."));
      return;
    }

    try {
      const principal = await verifyMachineApiKey(match[1]!);
      if (!principal) {
        next(new UnauthorizedError("A valid machine credential is required."));
        return;
      }
      if (!requiredScopes.every((scope) => principal.scopes.includes(scope))) {
        next(new ForbiddenError("The machine credential does not grant the required scope."));
        return;
      }
      req.machinePrincipal = principal;
      next();
    } catch (error) {
      next(error);
    }
  };
}
