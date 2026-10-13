"""LU14 · Exercise 1: a campus MCP server."""
from mcp.server import MCPServer

mcp = MCPServer("campus")  # the name the host will show

CAMPUSES = {
    "srm-ap": {"vacancies": 3, "joining": ["Asha R", "Karthik S"]},
    "lpu": {"vacancies": 5, "joining": ["Neha P"]},
    "kare": {"vacancies": 0, "joining": []},
}


@mcp.tool()
def open_vacancies(campus: str) -> int:
    """Open mentor vacancies at a campus. campus is a short code
    such as 'lpu'; read the campus://list resource for all codes."""
    return CAMPUSES[campus.lower()]["vacancies"]


@mcp.tool()
def mentors_joining_this_week(campus: str) -> list[str]:
    """Names of mentors expected to join a campus this week.
    campus is a short code such as 'srm-ap'."""
    return CAMPUSES[campus.lower()]["joining"]


@mcp.resource("campus://list")
def campus_list() -> str:
    """All campus codes this server knows, one per line."""
    return "\n".join(CAMPUSES)


@mcp.prompt()
def weekly_hiring_note(campus: str) -> str:
    """A ready-made request for a short weekly hiring update."""
    return (f"Using the campus tools, write a 4-line hiring update "
            f"for {campus}: vacancies, who joins this week, one risk.")


if __name__ == "__main__":
    mcp.run()
