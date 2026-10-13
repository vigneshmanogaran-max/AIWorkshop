"""LU14 · Exercise 1: a campus MCP server.

An MCP server offers tools, resources and prompts to any AI app (a "host")
that speaks the Model Context Protocol. Run this file, then open the
Inspector tab to try your server by hand.
"""
from mcp.server import MCPServer

mcp = MCPServer("campus")  # the name the host will show

# Toy data. In real life: a sheet or a database.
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


# TODO 1: make this a tool too, and give it a docstring the model can act on
#         (what it returns, and what format campus takes).
def mentors_joining_this_week(campus: str) -> list[str]:
    return CAMPUSES[campus.lower()]["joining"]


# TODO 2: add a resource at "campus://list" that returns every campus code,
#         one per line. Decorate a function with @mcp.resource("campus://list").


# TODO 3: add a prompt with @mcp.prompt(): a function
#         weekly_hiring_note(campus: str) -> str that returns a ready-made
#         request, e.g. "Using the campus tools, write a 4-line hiring update
#         for <campus>: vacancies, who joins this week, one risk."


if __name__ == "__main__":
    mcp.run()
