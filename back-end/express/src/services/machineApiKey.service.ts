import { createHash, randomBytes, timingSafeEqual } from "node:crypto";

import { prisma } from "../lib/prisma.js";

const KEY_PREFIX = "cdis_live_";
const SECRET_BYTES = 32;

export type MachinePrincipal = {
  id: string;
  name: string;
  scopes: string[];
};

export type CreatedMachineApiKey = {
  id: string;
  name: string;
  key: string;
  keyPrefix: string;
  scopes: string[];
  expiresAt: Date | null;
};

function digest(value: string): string {
  return createHash("sha256").update(value, "utf8").digest("hex");
}

function normalizeScopes(scopes: string[]): string[] {
  const normalized = [...new Set(scopes.map((scope) => scope.trim()))].sort();
  if (normalized.length === 0 || normalized.some((scope) => !/^[a-z][a-z0-9:_-]{0,99}$/.test(scope))) {
    throw new Error("At least one valid machine API key scope is required.");
  }
  return normalized;
}

/** Creates a high-entropy machine credential. The raw key is returned once and never persisted. */
export async function createMachineApiKey(input: {
  name: string;
  scopes: string[];
  expiresAt?: Date | null;
}): Promise<CreatedMachineApiKey> {
  const name = input.name.trim();
  if (!name || name.length > 100) throw new Error("Machine API key name must be 1–100 characters.");
  if (input.expiresAt && input.expiresAt <= new Date()) throw new Error("Expiry must be in the future.");

  const key = KEY_PREFIX + randomBytes(SECRET_BYTES).toString("base64url");
  const keyPrefix = key.slice(0, 20);
  const scopes = normalizeScopes(input.scopes);
  const record = await prisma.machineApiKey.create({
    data: { name, keyPrefix, secretHash: digest(key), scopes, expiresAt: input.expiresAt ?? null },
    select: { id: true, name: true, keyPrefix: true, scopes: true, expiresAt: true },
  });

  return { ...record, scopes: record.scopes as string[], key };
}

/** Resolves a machine principal without ever treating a human session as a machine credential. */
export async function verifyMachineApiKey(rawKey: string): Promise<MachinePrincipal | null> {
  if (!rawKey.startsWith(KEY_PREFIX) || rawKey.length > 128) return null;
  const keyPrefix = rawKey.slice(0, 20);
  const record = await prisma.machineApiKey.findUnique({ where: { keyPrefix } });
  if (!record || record.revokedAt || (record.expiresAt && record.expiresAt <= new Date())) return null;

  const supplied = Buffer.from(digest(rawKey), "hex");
  const stored = Buffer.from(record.secretHash, "hex");
  if (supplied.length !== stored.length || !timingSafeEqual(supplied, stored)) return null;

  await prisma.machineApiKey.update({ where: { id: record.id }, data: { lastUsedAt: new Date() } });
  return { id: record.id, name: record.name, scopes: record.scopes as string[] };
}

/** Lists metadata only; hashes and raw credentials are never returned. */
export async function listMachineApiKeys() {
  return prisma.machineApiKey.findMany({
    orderBy: { createdAt: "desc" },
    select: {
      id: true, name: true, keyPrefix: true, scopes: true,
      expiresAt: true, revokedAt: true, lastUsedAt: true, createdAt: true,
    },
  });
}

export async function revokeMachineApiKey(id: string): Promise<void> {
  await prisma.machineApiKey.updateMany({
    where: { id, revokedAt: null },
    data: { revokedAt: new Date() },
  });
}
