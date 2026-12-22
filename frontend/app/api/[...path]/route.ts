import { checkAccess } from "../../../access";

export const runtime = "nodejs";
export const maxDuration = 180;
export const dynamic = "force-dynamic";

async function forward(request: Request) {
  if (process.env.AEGIS_CLOUD !== "1") return new Response(null, { status: 404 });
  const denied = checkAccess(request);
  if (denied) return denied;

  const key = process.env.AEGIS_PROXY_KEY || "";
  const origin = process.env.API_URL || "";
  if (!/^[a-zA-Z0-9_-]{32,128}$/.test(key) || !/^https:\/\/[a-z0-9.-]+$/.test(origin)) {
    return Response.json({ detail: "Check the server API URL and proxy key." }, { status: 503 });
  }
  const url = new URL(request.url);
  if (!/^\/api\/[a-zA-Z0-9_/-]+$/.test(url.pathname)) return new Response(null, {status: 400});
  const headers = new Headers({ "x-aegis-proxy": key, "accept-encoding": "identity" });
  for (const name of ["content-type", "x-aegis"]) {
    const value = request.headers.get(name);
    if (value) headers.set(name, value);
  }
  const session = request.headers.get("cookie")?.split(";").map(v => v.trim()).find(v => v.startsWith("aegis="));
  if (session) headers.set("cookie", session);
  if (request.method === "POST" && headers.get("x-aegis") !== "1") {
    return new Response(null, { status: 403 });
  }
  try {
    const response = await fetch(origin + url.pathname + url.search, {
      method: request.method, headers, redirect: "error", cache: "no-store",
      body: request.method === "POST" ? await request.arrayBuffer() : undefined,
      signal: AbortSignal.timeout(165000),
    });
    const result = new Headers({ "cache-control": "private, no-store", "x-content-type-options": "nosniff" });
    for (const name of ["content-type", "content-disposition", "set-cookie", "x-frame-options", "referrer-policy"]) {
      const value = response.headers.get(name);
      if (value) result.set(name, value);
    }
    return new Response(response.body, { status: response.status, headers: result });
  } catch {
    return Response.json({ detail: "Backend unavailable. Wait for Render to wake up and retry." }, { status: 503 });
  }
}

export { forward as GET, forward as POST };
