"""Read-only, stdio tools. Authenticate each invocation against a local API."""

from mcp.server.fastmcp import FastMCP
from typing import Literal
import httpx, os

mcp = FastMCP("AegisAI")


def invoke(action,query="",doc="",extra=""):
    try:
        return request(action,query,doc,extra)
    except (KeyError,httpx.HTTPError,ValueError):
        return {"error":"Check the local service and account configuration."}


def request(action,query,doc,extra):
    with httpx.Client(
        base_url="http://127.0.0.1:8000/api/",
        headers={"x-aegis": "1"},
        timeout=20,
        trust_env=False,
    ) as c:
        r = c.post(
            "auth/login",
            json={
                "email": os.environ["AEGIS_EMAIL"],
                "password": os.environ["AEGIS_PASSWORD"],
            },
        )
        if not r.is_success:
            return {"error": "Authentication required"}
        try:
            result = c.post("tools/" + action, json={"value": query,"id":doc,"extra":extra})
            return result.json() if result.is_success else {"error": "Request denied"}
        finally:
            c.post("auth/logout", json={})


@mcp.tool()
def search_documents(query: str) -> dict:
    """Look up indexed clauses in the account's default workspace."""
    if not 2 <= len(query) <= 200:
        return {"error": "Use 2 to 200 characters"}
    return invoke("search", query)


@mcp.tool()
def get_risk_findings() -> dict:
    """List up to twenty recent assessment decisions."""
    return invoke("findings")


@mcp.tool()
def get_document_metadata(document_id: str) -> dict:
    """Retrieve one document's title, type, version and passage count."""
    return invoke("metadata",doc=document_id)


@mcp.tool()
def retrieve_clause(document_id: str, section: int) -> dict:
    """Read a numbered passage in a document the caller can access."""
    if not 1 <= section <= 500:
        return {"error": "Section must be 1–500"}
    return invoke("clause",str(section),document_id)


@mcp.tool()
def compare_requirements(reference_id: str,target_id: str,category: str="") -> dict:
    """Preview clause comparisons without recording a decision or changing the registry."""
    if len(category)>80:
        return {"error":"Choose a category from the app"}
    return invoke("preview",target_id,reference_id,category)


@mcp.tool()
def get_review_status(finding_id: str) -> dict:
    """Return the current decision on a workspace finding."""
    return invoke("decision",doc=finding_id)


@mcp.tool()
def generate_draft_report() -> dict:
    """Summarize assessment counts by classification and status."""
    return invoke("summary")


if __name__ == "__main__":
    mcp.run(transport="stdio")
