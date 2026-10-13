"""LU13 · Exercise 2: speak the protocol by hand.

A host (Claude Desktop, Cursor, your agent) talks to an MCP server with
JSON-RPC 2.0 messages. Every message has "jsonrpc": "2.0", a numeric "id",
a "method" and usually "params". Here YOU are the host.
"""
import json

# ---------- the server (already written; LU14 is where you build one) ----------
from mcp.server import MCPServer

server = MCPServer("campus")
CAMPUSES = {"srm-ap": 3, "lpu": 5, "kare": 0}


@server.tool()
def open_vacancies(campus: str) -> int:
    """Open mentor vacancies at a campus (short code, e.g. 'lpu')."""
    return CAMPUSES[campus]


@server.resource("campus://list")
def campus_list() -> str:
    """All campus codes, one per line."""
    return "\n".join(CAMPUSES)


def send(message):
    """Deliver one message to the server and print both directions."""
    print("host → server:", json.dumps(message))
    reply = server.handle(message)
    print("server → host:", json.dumps(reply), "\n")
    return reply


# ---------- you are the host ----------
# 1. The handshake. Fill in params: protocolVersion "2025-11-25",
#    capabilities {} and clientInfo {"name": ..., "version": ...}.
INIT = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-11-25", "capabilities": {},
                   "clientInfo": {"name": "my-host", "version": "0.1"}}}

LIST_TOOLS = {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}

CALL = {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "open_vacancies", "arguments": {"campus": "lpu"}}}

READ = {"jsonrpc": "2.0", "id": 4, "method": "resources/read",
        "params": {"uri": "campus://list"}}

for message in (INIT, LIST_TOOLS, CALL, READ):
    send(message)
