"""LU14 · Exercise 2: harden the server.

Try open_vacancies with " LPU " or "xyz" in the Inspector first. The model
gets a vague "Error executing tool", so it can't correct itself.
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

# A label the host can show: these tools never change anything.
READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False)


def find(campus: str) -> dict:
    """Clean the input, check its shape, then look it up."""
    # TODO 1: trim spaces and lower-case the input.
    # TODO 2: if it isn't 2-20 letters or hyphens, raise ToolError with a
    #         message saying what a valid code looks like.
    #         Hint: re.fullmatch(r"[a-z\-]{2,20}", code)
    # TODO 3: if it isn't in CAMPUSES, raise ToolError listing the valid codes.
    #         A ToolError's message is sent back to the model.
    return CAMPUSES[campus]


# TODO 4: mark both tools read-only: @mcp.tool(annotations=READ_ONLY)
@mcp.tool()
def open_vacancies(campus: str) -> int:
    """Open mentor vacancies at a campus (short code, e.g. 'lpu')."""
    return find(campus)["vacancies"]


@mcp.tool()
def mentors_joining_this_week(campus: str) -> list[str]:
    """Names of mentors expected to join a campus this week."""
    return find(campus)["joining"]


@mcp.resource("campus://list")
def campus_list() -> str:
    """All campus codes this server knows, one per line."""
    return "\n".join(CAMPUSES)


if __name__ == "__main__":
    mcp.run()
