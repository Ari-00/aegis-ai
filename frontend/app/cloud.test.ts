import { afterEach, test, expect, vi } from "vitest";
import { GET, POST } from "./api/[...path]/route";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});

function setup() {
  vi.stubEnv("AEGIS_CLOUD", "1");
  vi.stubEnv("API_URL", "https://backend.example.org");
  vi.stubEnv("AEGIS_PROXY_KEY", "z".repeat(40));
  return {};
}

test("cloud API passes through app login and requires the POST marker", async () => {
  const headers = setup();
  const url = "https://example.org/api/auth/register";
  vi.stubGlobal("fetch", vi.fn(async () => new Response("{}", { status: 401 })));
  const response = await GET(new Request("https://example.org/api/state"));
  expect(response.status).toBe(401);
  expect(response.headers.has("www-authenticate")).toBe(false);
  expect(fetch).toHaveBeenCalledOnce();
  expect((await POST(new Request(url, { method: "POST", headers }))).status).toBe(403);
});

test("only the gateway key and app credentials go to the fixed upstream", async () => {
  const headers = setup();
  const upstream = vi.fn(async (url: string, init: RequestInit) => {
    expect(url).toBe("https://backend.example.org/api/state");
    const h = new Headers(init.headers);
    expect(h.get("x-aegis-proxy")).toBe("z".repeat(40));
    expect(h.has("authorization")).toBe(false);
    expect(h.get("cookie")).toBe("aegis=sample");
    return new Response("{}", { headers: { "set-cookie": "aegis=updated; Secure; HttpOnly" } });
  });
  vi.stubGlobal("fetch", upstream);
  const res = await GET(new Request("https://example.org/api/state", {
    headers: { ...headers, cookie: "other=value; aegis=sample", "x-aegis-proxy": "ignored" },
  }));
  expect(res.status).toBe(200);
  expect(res.headers.get("set-cookie")).toContain("HttpOnly");
  expect(res.headers.has("x-aegis-proxy")).toBe(false);
  expect(res.headers.get("cache-control")).toContain("no-store");
});
