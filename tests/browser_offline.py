from playwright.sync_api import sync_playwright
import os, subprocess, time, json, tempfile, httpx, sys
from pathlib import Path


def trial():
    with sync_playwright() as p:
        b = p.chromium.launch(
            executable_path=os.getenv("CHROMIUM"), args=["--no-sandbox"]
        )
        t = b.new_page(viewport={"width": 1536, "height": 920})
        t.set_default_timeout(24000)
        t.on("pageerror", lambda e: print("Page error", e, flush=True))
        t.goto("http://127.0.0.1:3000")

        def btn(name):
            return t.get_by_role("button", name=name, exact=True).first

        def click(name):
            btn(name).click()

        t.get_by_role("heading", name="Overview").wait_for()
        t.evaluate("document.fonts.ready")
        t.screenshot(path="/tmp/offline-overview.png", full_page=True)
        checks = ["demo dashboard"]
        for w in [390, 820, 1366]:
            t.set_viewport_size({"width": w, "height": 850})
            t.wait_for_timeout(300)
            t.screenshot(path=f"/tmp/view{w}.png", full_page=True)
            assert t.evaluate("document.documentElement.scrollWidth<=innerWidth"), w
            checks.append(str(w) + "px viewport")
        click("AI Workspace")
        errors=[]
        t.on("pageerror",lambda e:errors.append(str(e)))
        t.get_by_label("Retrieval",exact=True).select_option(label="Agentic")
        t.get_by_label("Evidence count",exact=True).select_option(label="4")
        q="Compare the backup requirements of Northstar and Meridian. Identify compliance conflicts against the internal security standard, calculate the difference in hours, and provide supporting document citations."
        def submit(question):
            t.get_by_label("Question",exact=True).fill(question)
            with t.expect_response(lambda r: r.url.endswith("/api/ask")) as rsp:
                click("Ask AegisAI")
            assert rsp.value.ok
        assert t.get_by_label("Model",exact=True).input_value()=="Ollama"
        checks.append("automatic Ollama selection")
        submit(q)
        t.get_by_text("Local model unavailable",exact=False).first.wait_for()
        assert "24 hours longer" in t.locator("body").inner_text()
        assert not t.locator(".answerDraft").count()
        checks.append("offline Ollama fallback with calculated comparison")
        t.locator("article .link").filter(has_text="Northstar Master Agreement").first.click()
        t.locator(".highlight").first.wait_for()
        assert "48 hours" in t.locator(".highlight").first.inner_text()
        checks.append("fallback citation opens original text")
        assert not errors,errors
        print(checks)
        b.close()
with tempfile.TemporaryDirectory() as tmp:
    api = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--no-access-log"],
        env={**os.environ, "DATA_DIR": tmp},
    )
    web = subprocess.Popen(
        ["node", "node_modules/next/dist/bin/next", "start", "-H", "127.0.0.1"],
        cwd="frontend",
    )
    try:
        for _ in range(100):
            try:
                if (
                    httpx.get(
                        trust_env=False, url="http://127.0.0.1:8000/health"
                    ).status_code
                    == 200
                ):
                    break
            except Exception:
                pass
            time.sleep(0.5)
        for _ in range(60):
            try:
                if httpx.get("http://127.0.0.1:3000/", trust_env=False).is_success:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(0.5)
        trial()
    finally:
        api.terminate()
        web.terminate()
