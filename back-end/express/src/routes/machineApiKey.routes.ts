import { Router } from "express";
import { z } from "zod";

import { requireCsrfToken } from "../middlewares/csrf.js";
import { requireAuth } from "../middlewares/requireAuth.js";
import { requirePermission } from "../middlewares/requirePermission.js";
import { validateBody } from "../middlewares/validate.js";
import {
  createMachineApiKey,
  listMachineApiKeys,
  revokeMachineApiKey,
} from "../services/machineApiKey.service.js";
import { sendSuccess } from "../utils/apiResponse.js";

const createSchema = z.object({
  name: z.string().trim().min(1).max(100),
  scopes: z.array(z.string().regex(/^[a-z][a-z0-9:_-]{0,99}$/)).min(1).max(50),
  expiresAt: z.iso.datetime().optional(),
});

export const machineApiKeyRouter = Router();
const manageKeys = [requireAuth, requirePermission("roles:manage")];

machineApiKeyRouter.get("/", ...manageKeys, async (_req, res) => {
  sendSuccess(res, { keys: await listMachineApiKeys() });
});

machineApiKeyRouter.post(
  "/",
  ...manageKeys,
  requireCsrfToken,
  validateBody(createSchema),
  async (req, res) => {
    const result = await createMachineApiKey({
      name: req.body.name,
      scopes: req.body.scopes,
      expiresAt: req.body.expiresAt ? new Date(req.body.expiresAt) : null,
    });
    // The raw secret is returned only in this response. List endpoints never expose it.
    sendSuccess(res, result, 201);
  },
);

machineApiKeyRouter.delete("/:id", ...manageKeys, requireCsrfToken, async (req, res) => {
  await revokeMachineApiKey(String(req.params.id));
  sendSuccess(res, { message: "Machine API key revoked." });
});
