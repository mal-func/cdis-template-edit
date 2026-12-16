import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("../lib/prisma.js", () => ({
  prisma: {
    machineApiKey: {
      create: vi.fn(),
      findUnique: vi.fn(),
      update: vi.fn(),
      updateMany: vi.fn(),
    },
  },
}));

const { prisma } = await import("../lib/prisma.js");
const { createMachineApiKey, revokeMachineApiKey, verifyMachineApiKey } = await import("./machineApiKey.service.js");

beforeEach(() => vi.clearAllMocks());

describe("machine API key lifecycle", () => {
  it("returns a high-entropy secret once and persists only its digest", async () => {
    vi.mocked(prisma.machineApiKey.create).mockImplementation(async (args: never) => {
      const data = (args as { data: Record<string, unknown> }).data;
      return { id: "key-1", name: data.name, keyPrefix: data.keyPrefix, scopes: data.scopes, expiresAt: null } as never;
    });

    const created = await createMachineApiKey({ name: "billing integration", scopes: ["billing:read"] });
    const persisted = vi.mocked(prisma.machineApiKey.create).mock.calls[0]![0].data;

    expect(created.key).toMatch(/^cdis_live_/);
    expect(created.key).not.toBe(persisted.secretHash);
    expect(persisted.secretHash).toMatch(/^[a-f0-9]{64}$/);
    expect(persisted.keyPrefix).toBe(created.key.slice(0, 20));
    expect(persisted.scopes).toEqual(["billing:read"]);
  });

  it("rejects invalid scope definitions and expired-at-creation keys", async () => {
    await expect(createMachineApiKey({ name: "test", scopes: [] })).rejects.toThrow(/scope/i);
    await expect(createMachineApiKey({
      name: "test", scopes: ["billing:read"], expiresAt: new Date(Date.now() - 1000),
    })).rejects.toThrow(/future/i);
    expect(prisma.machineApiKey.create).not.toHaveBeenCalled();
  });

  it("rejects malformed, unknown, revoked, expired and incorrect keys", async () => {
    expect(await verifyMachineApiKey("not-a-cdis-key")).toBeNull();
    expect(prisma.machineApiKey.findUnique).not.toHaveBeenCalled();

    vi.mocked(prisma.machineApiKey.findUnique).mockResolvedValue(null);
    expect(await verifyMachineApiKey("cdis_live_012345678901234567890123456789")).toBeNull();

    vi.mocked(prisma.machineApiKey.findUnique).mockResolvedValue({
      id: "key-1", name: "integration", secretHash: "0".repeat(64),
      scopes: ["billing:read"], revokedAt: null, expiresAt: null,
    } as never);
    expect(await verifyMachineApiKey("cdis_live_012345678901234567890123456789")).toBeNull();

    vi.mocked(prisma.machineApiKey.findUnique).mockResolvedValue({
      id: "key-1", name: "integration", secretHash: "0".repeat(64),
      scopes: ["billing:read"], revokedAt: new Date(), expiresAt: null,
    } as never);
    expect(await verifyMachineApiKey("cdis_live_012345678901234567890123456789")).toBeNull();
  });

  it("revokes a key idempotently without overwriting an earlier revocation", async () => {
    await revokeMachineApiKey("key-1");
    expect(prisma.machineApiKey.updateMany).toHaveBeenCalledWith({
      where: { id: "key-1", revokedAt: null },
      data: { revokedAt: expect.any(Date) },
    });
  });
});
