"""LU14 · Exercise 3: use your server from a host.

Press Run, then open the Ask tab. A host app (like Claude Desktop) connects
to this server and offers its tools to a model. Watch the Protocol tab.
"""
import re

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

mcp = MCPServer("campus")

CAMPUSES = {
    "srm-ap": {"vacancies": 3, "joining": ["Asha R", "Karthik S"]},
    "lpu": {"vacancies": 5, "joining": ["Neha P"]},
    "kare": {"vacancies": 0, "joining": []},
}

READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False)


def find(campus: str) -> dict:
    """Clean the input, check its shape, then look it up."""
    code = campus.strip().lower()
    if not re.fullmatch(r"[a-z\-]{2,20}", code):
        raise ToolError("campus must be a short code like 'lpu'")
    if code not in CAMPUSES:
        raise ToolError(f"unknown campus; valid: {', '.join(CAMPUSES)}")
    return CAMPUSES[code]


@mcp.tool(annotations=READ_ONLY)
def open_vacancies(campus: str) -> int:
    """Open mentor vacancies at a campus (short code, e.g. 'lpu')."""
    return find(campus)["vacancies"]


@mcp.tool(annotations=READ_ONLY)
def mentors_joining_this_week(campus: str) -> list[str]:
    """Names of mentors expected to join a campus this week."""
    return find(campus)["joining"]


@mcp.resource("campus://list")
def campus_list() -> str:
    """All campus codes this server knows, one per line."""
    return "\n".join(CAMPUSES)


if __name__ == "__main__":
    mcp.run()
