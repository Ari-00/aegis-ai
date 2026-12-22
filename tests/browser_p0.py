from playwright.sync_api import sync_playwright
import os, subprocess, time, json, tempfile, httpx, sys
from pathlib import Path


def trial():
    with sync_playwright() as p:
        b = p.chromium.launch(
            executable_path=os.getenv("CHROMIUM"), args=["--no-sandbox"]
        )
        t = b.new_page(viewport={"width": 1536, "height": 920})
        t.set_default_timeout(18000)
        t.on("response",lambda r:print(r.status,r.url) if r.status>=400 else None)
        t.on("pageerror", lambda e: print("Page error", e, flush=True))
        t.goto("http://127.0.0.1:3000")

        def btn(name):
            return t.get_by_role("button", name=name, exact=True).first

        def click(name):
            btn(name).click()

        t.get_by_role("heading", name="Overview").wait_for()
        t.evaluate("document.fonts.ready")
        t.screenshot(path="/tmp/overview.png", full_page=True)
        checks = ["demo dashboard"]
        for w in [390, 820, 1366, 1920]:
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
        submit(q)
        t.get_by_text("24 hours longer",exact=False).first.wait_for()
        assert "0 hours difference" in t.locator("body").inner_text()
        checks.append("calculated 24h and 0h gaps")
        t.screenshot(path="/tmp/aegcompare.png",full_page=True)
        assert t.locator('.interval').count()==3
        t.locator(".interval.longer").click()
        t.locator(".highlight").first.wait_for()
        assert "48 hours" in t.locator(".highlight").first.inner_text()
        t.keyboard.press("Escape")
        t.locator('[role="dialog"]').wait_for(state='hidden')
        assert t.locator(".interval.longer").evaluate("(e)=>e===document.activeElement")
        checks.append("interval link, Escape and focus return")
        t.get_by_text("Response timing").first.click()
        assert "Retrieval" in t.locator(".timing").inner_text()
        checks.append("timing details")
        click("Theme")
        t.locator(".dark").first.wait_for()
        t.screenshot(path="/tmp/dark.png", full_page=True)
        click("Theme")
        checks.append("dark and light")
        for w in [390,820,1366,1920]:
            t.set_viewport_size({"width":w,"height":900})
            t.wait_for_timeout(150)
            assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'), w
            assert t.locator('.interval.longer').evaluate('e=>e.scrollWidth<=e.clientWidth+1'), w
            if w==390:
                t.locator(".interval.longer").click()
                t.locator(".highlight").first.wait_for()
                click("Close")
            checks.append(f"comparison {w}px")
        for title,hours in [("Internal Security Standard",24),("Meridian Data Processing Addendum",24),("Northstar Master Agreement",48)]:
            t.locator("article .link").filter(has_text=title).first.click()
            t.locator(".highlight").first.wait_for()
            assert f"{hours} hours" in t.locator(".highlight").first.inner_text()
            click("Close")
            checks.append(title+" exact citation")
        t.get_by_label("Question",exact=True).fill(q)
        t.get_by_label("Question",exact=True).press("Control+Enter")
        t.get_by_text("Cache Exact",exact=False).first.wait_for()
        checks.append("exact cache repeat")
        submit("What is the company's employee salary structure?")
        t.get_by_text("Insufficient evidence",exact=False).first.wait_for()
        checks.append("salary abstention")
        if os.getenv("GGUF"):
            t.get_by_label("Model", exact=True).select_option(label="Qwen Local")
            t.get_by_label("Retrieval", exact=True).select_option(label="Agentic")
            t.get_by_label("Question", exact=True).fill(
                q
            )
            click("Ask AegisAI")
            t.locator(".answerDraft").wait_for(timeout=150000)
            t.screenshot(path="benchmarks/p0/draft.png", full_page=True)
            t.locator(".answerDraft button").first.click()
            t.locator(".highlight").wait_for()
            click("Close")
            checks.append("generated answer to evidence")
            t.get_by_label("Model", exact=True).select_option(label="Extractive")
        t.get_by_label("Retrieval",exact=True).select_option(label="Reranked")

        t.get_by_label("Question", exact=True).fill(
            "How long may Meridian retain customer records after termination?"
        )
        click("Ask AegisAI")
        t.locator("article .link").first.click()
        assert t.locator(".highlight").count() == 1
        checks.append("question to highlighted citation")
        click("Close")
        click("Follow up")
        t.get_by_label("Question", exact=True).fill("Explain that")
        click("Ask AegisAI")
        t.get_by_text("Following up on", exact=False).first.wait_for()
        checks.append("follow-up on scoped documents")
        click("Documents")
        click("Upload Document")
        t.locator("input[type=file]").set_input_files(
            dict(
                name="Annex.txt",
                mimeType="text/plain",
                buffer=b"Customer records may be retained for up to 90 days after termination.",
            )
        )
        t.get_by_text("Annex", exact=True).wait_for()
        checks.append("upload")
        click("Compliance Analysis")
        t.get_by_label("Target", exact=True).select_option(label="Annex")
        click("Run Analysis")
        t.locator("td button").filter(has_text="Annex").first.click()
        t.get_by_label("Decision", exact=True).select_option(label="Approved")
        t.get_by_placeholder("Review note or reason for override").fill(
            "Verified against source"
        )
        click("Save decision")
        t.get_by_text("Approved", exact=True).first.wait_for()
        checks.append("compare and review")
        t.locator("td button").filter(has_text="Annex").first.click()
        t.get_by_text("Review history", exact=True).click()
        t.locator("details article").filter(
            has_text="Verified against source"
        ).first.wait_for()
        click("Close")
        checks.append("review history")
        click("Documents")
        click("Upload Document")
        import fitz
        pdf=fitz.open()
        page=pdf.new_page()
        page.insert_text((55,140),"Complete a backup every 36 hours.",fontsize=19)
        scan=fitz.open()
        scan_page=scan.new_page()
        scan_page.insert_image(scan_page.rect,stream=page.get_pixmap(matrix=fitz.Matrix(2,2)).tobytes("png"))
        t.locator("input[type=file]").set_input_files(dict(name="Orchid.pdf",mimeType="application/pdf",buffer=scan.tobytes(deflate=True)))
        t.get_by_text("OCR · Ready",exact=True).first.wait_for()
        t.locator("button.doc").filter(has_text="Orchid").first.click()
        t.get_by_text("Complete a backup every 36 hours.",exact=False).first.wait_for()
        click("Close")
        checks.append("image-only PDF OCR and document viewer")
        click("Agent Workflows")
        t.get_by_label("Batch category",exact=True).select_option(label="Backup recovery")
        t.locator(".reviewPlan summary").click()
        click("Use review plan")
        assert t.locator(".batchGrid input:checked").count()>0
        click("Clear targets")
        assert not t.locator(".batchGrid input:checked").count()
        checks.append("risk-ranked review plan selection and reset")
        t.locator(".batchGrid label").filter(has_text="Orchid").click()
        click("Run batch review")
        t.get_by_text("Existing decisions preserved").first.wait_for()
        checks.append("batch policy review")
        t.screenshot(path="/tmp/workflows.png",full_page=True)
        click("Knowledge Graph")
        t.locator(".react-flow__edge").first.wait_for(state="attached")
        t.wait_for_timeout(350)
        assert t.locator(".react-flow__handle.source").first.bounding_box()["width"]<18
        click("Next links")
        t.get_by_text("Checks 7–12",exact=False).first.wait_for()
        click("Previous links")
        t.wait_for_timeout(450)
        checks.append("graph pagination and visible handles")
        t.screenshot(path="/tmp/graph.png",full_page=True)
        click("Ask about latest link")
        assert t.get_by_label("Retrieval",exact=True).input_value()=="Graph"
        click("Ask AegisAI")
        t.get_by_text("Review linked assessment",exact=True).first.click()
        t.get_by_role("dialog",name="Assessment details").wait_for()
        click("Close")
        checks.append("graph retrieval to assessment")
        for name in [
            "Risk Register",
            "Knowledge Graph",
            "Agent Workflows",
            "Evaluation Lab",
            "Reports",
            "Observability",
            "Audit Logs",
            "Settings",
        ]:
            click(name)
            t.get_by_role("heading", name=name, exact=True).first.wait_for()
        checks.append("secondary navigation")
        click("Reports")
        assert btn("Approve full report").is_disabled()
        checks.append("pending findings block final approval")
        click("Settings")
        click("Sign out")
        t.get_by_placeholder("Email address").wait_for()
        checks.append("logout")
        import uuid
        email=uuid.uuid4().hex+"@example.org"
        secret=uuid.uuid4().hex
        click("Create account")
        t.get_by_placeholder("Full name").fill("Local Reviewer")
        t.get_by_placeholder("Email address").fill(email)
        t.get_by_placeholder("Password · 10+ characters").fill(secret)
        click("Continue")
        click("Settings")
        t.get_by_text("Account recovery",exact=True).click()
        t.get_by_placeholder("Current password").fill(secret)
        click("Create recovery code")
        token=t.locator("details code").inner_text()
        click("Sign out")
        click("Use recovery code")
        t.get_by_placeholder("Email address").fill(email)
        t.get_by_placeholder("One-time recovery code").fill(token)
        t.get_by_placeholder("New password · 10+ characters").fill(uuid.uuid4().hex)
        click("Continue")
        click("Documents")
        checks.append("local account registration and password recovery")
        click("Upload Document")
        t.get_by_label("Admins only",exact=False).check()
        t.locator("input[type=file]").set_input_files(dict(name="Secret.txt",mimeType="text/plain",buffer=b"Complete a backup every 38 hours."))
        t.locator("button.doc").filter(has_text="Admins only").first.click()
        t.on("dialog",lambda d:d.accept())
        click("Share with workspace")
        t.locator("button.doc").filter(has_text="Secret").first.click()
        click("Restrict to admins")
        t.locator("button.doc").filter(has_text="Admins only").first.wait_for()
        checks.append("private upload, sharing and restricting a document")
        assert not errors, errors
        b.close()
        print(json.dumps(checks))
        Path("benchmarks/p0/browser.json").write_text(json.dumps(checks))


os.environ.pop("AEGIS_DATABASE_URL",None)
os.environ.pop("AEGIS_WORKERS",None)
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
