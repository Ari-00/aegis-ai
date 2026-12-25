// @vitest-environment jsdom
import React from "react";
import { test, expect, vi, afterEach } from "vitest";
import { render, screen, cleanup, fireEvent, waitFor } from "@testing-library/react";
import App from "./page";
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  localStorage.clear();
});
test("registration is accessible after sign out", async () => {
  localStorage.setItem("visited", "1");
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => ({ status: 401 })),
  );
  render(<App />);
  fireEvent.click(await screen.findByText("Create account"));
  expect(screen.getByPlaceholderText("Full name")).toBeTruthy();
});
test("shows empty real workspace and opens upload dialog", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => ({
      status: 200,
      ok: true,
      json: async () => ({
        user: { name: "Test User", role: "Admin", w: "w", space: "Test" },
        spaces: [{ name: "Test", id: "w" }],
        docs: [],
        findings: [],
        topics: [],
        chats: [],
        events: [],
        encoder: "Hashing",
      }),
    })),
  );
  render(<App />);
  expect(await screen.findByText("No matching assessments")).toBeTruthy();
  fireEvent.click(screen.getByText("Upload Document"));
  expect(screen.getByRole("dialog")).toBeTruthy();
  fireEvent.keyDown(window, { key: "Escape" });
  expect(screen.queryByRole("dialog")).toBeNull();
  const docs = screen.getByTitle("Documents");
  fireEvent.click(docs);
  expect(location.search).toBe("?view=documents");
  fireEvent.click(docs);
  window.history.back();
  await waitFor(() => expect(screen.getByTitle("Overview").getAttribute("aria-current")).toBe("page"));
  window.history.forward();
  await waitFor(() => expect(docs.getAttribute("aria-current")).toBe("page"));
});

test("a temporary gateway failure recovers to signed-out without replaying a login", async () => {
  localStorage.setItem("visited", "1");
  const request = vi.fn()
    .mockResolvedValueOnce({ status: 502 })
    .mockResolvedValueOnce({ status: 401 });
  vi.stubGlobal("fetch", request);
  render(<App />);
  expect(await screen.findByText("Explore a private demo", {}, { timeout: 4000 })).toBeTruthy();
  expect(request.mock.calls.map(([url, init]) => [url, init.method])).toEqual([
    ["/api/state", "GET"], ["/api/state", "GET"],
  ]);
});
