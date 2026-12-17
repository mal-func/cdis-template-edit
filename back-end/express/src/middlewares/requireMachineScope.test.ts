import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("../services/machineApiKey.service.js", () => ({
  verifyMachineApiKey: vi.fn(),
}));
const { verifyMachineApiKey } = await import("../services/machineApiKey.service.js");
const { requireMachineScope } = await import("./requireMachineScope.js");

function request(authorization?: string) {
  return { header: vi.fn().mockReturnValue(authorization) } as never;
}
function response() { return {} as never; }

beforeEach(() => vi.clearAllMocks());

describe("requireMachineScope", () => {
  it("rejects requests without a bearer header (including cookie-only human sessions)", async () => {
    const next = vi.fn();
    await requireMachineScope("reports:read")(request(), response(), next);
    expect(next).toHaveBeenCalledWith(expect.objectContaining({ statusCode: 401 }));
    expect(verifyMachineApiKey).not.toHaveBeenCalled();
  });

  it("rejects invalid machine keys", async () => {
    vi.mocked(verifyMachineApiKey).mockResolvedValue(null);
    const next = vi.fn();
    await requireMachineScope("reports:read")(request("Bearer invalid"), response(), next);
    expect(next).toHaveBeenCalledWith(expect.objectContaining({ statusCode: 401 }));
  });

  it("accepts a valid machine key with all required scopes", async () => {
    vi.mocked(verifyMachineApiKey).mockResolvedValue({
      id: "key-1", name: "reports", scopes: ["reports:read", "reports:export"],
    });
    const req = request("Bearer cdis_live_secret") as { machinePrincipal?: unknown };
    const next = vi.fn();
    await requireMachineScope("reports:read", "reports:export")(req as never, response(), next);
    expect(req.machinePrincipal).toEqual({
      id: "key-1", name: "reports", scopes: ["reports:read", "reports:export"],
    });
    expect(next).toHaveBeenCalledWith();
  });

  it("rejects a valid key that lacks a required scope", async () => {
    vi.mocked(verifyMachineApiKey).mockResolvedValue({
      id: "key-1", name: "reports", scopes: ["reports:read"],
    });
    const next = vi.fn();
    await requireMachineScope("reports:write")(request("Bearer cdis_live_secret"), response(), next);
    expect(next).toHaveBeenCalledWith(expect.objectContaining({ statusCode: 403 }));
  });
});

describe("requireMachineScope bearer parsing", () => {
  it.each(["Basic abc", "Bearer", "Bearer "])("rejects malformed authorization header %s", async (authorization) => {
    const next = vi.fn();
    await requireMachineScope("reports:read")(request(authorization), response(), next);
    expect(next).toHaveBeenCalledWith(expect.objectContaining({ statusCode: 401 }));
    expect(verifyMachineApiKey).not.toHaveBeenCalled();
  });
});
