import { timingSafeEqual } from "node:crypto";

export function checkAccess(request: Request) {
  const password = process.env.AEGIS_SITE_PASSWORD || "";
  if (!/^[a-zA-Z0-9_-]{16,128}$/.test(password)) {
    return new Response("Set AEGIS_SITE_PASSWORD on the server.", { status: 503 });
  }
  const expected = Buffer.from("Basic " + Buffer.from("reviewer:" + password).toString("base64"));
  const actual = Buffer.from(request.headers.get("authorization") || "");
  if (expected.length !== actual.length || !timingSafeEqual(expected, actual)) {
    return new Response("Reviewer sign-in required", {
      status: 401,
      headers: { "WWW-Authenticate": 'Basic realm="AegisAI"', "Cache-Control": "no-store" },
    });
  }
  return null;
}
