import { NextResponse } from "next/server";
import { checkAccess } from "./access";

export function proxy(request: Request) {
  if (process.env.AEGIS_CLOUD === "1" || process.env.VERCEL === "1") {
    return checkAccess(request) || NextResponse.next();
  }
  return NextResponse.next();
}
export const config = { matcher: ["/"] };
