// @vitest-environment jsdom
import React from "react";
import { test, expect, vi, afterEach } from "vitest";
import { render, screen, cleanup, fireEvent } from "@testing-library/react";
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
});
