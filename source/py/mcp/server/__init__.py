"""Workshop edition of the MCP Python SDK v2 high-level server.

Same spelling as `pip install "mcp>=2"`:  from mcp.server import MCPServer
The decorators, docstrings, type hints and errors behave the same way.
mcp.run() connects the server to the workshop's in-browser host instead of
stdio pipes.
"""
import inspect
import json
import re
import typing

from .mcpserver.exceptions import ToolError

PROTOCOL_VERSION = "2025-11-25"


def _schema_for(fn, skip=()):
    """JSON schema for a function's arguments, from its type hints."""
    from pydantic import create_model
    sig = inspect.signature(fn)
    try:
        hints = typing.get_type_hints(fn)
    except Exception:
        hints = {}
    fields = {}
    for pname, p in sig.parameters.items():
        if pname in skip or p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD):
            continue
        ann = hints.get(pname, typing.Any)
        default = ... if p.default is inspect.Parameter.empty else p.default
        fields[pname] = (ann, default)
    model = create_model(f"{fn.__name__}Arguments", **fields)
    return model, model.model_json_schema()


def _to_text(value):
    if isinstance(value, str):
        return value
    try:
        return json.dumps(value, ensure_ascii=False, default=str)
    except TypeError:
        return str(value)


class MCPServer:
    def __init__(self, name="server", instructions=None, **kwargs):
        self.name = name
        self.instructions = instructions
        self._tools = {}
        self._resources = {}
        self._prompts = {}
        self.server_log = []

    # ------------------------------------------------------------ decorators
    def tool(self, name=None, title=None, description=None, annotations=None,
             structured_output=None):
        if callable(name):  # used as @mcp.tool without brackets
            fn, name = name, None
            self._add_tool(fn, None, None, None, None)
            return fn

        def deco(fn):
            self._add_tool(fn, name, title, description, annotations)
            return fn
        return deco

    def _add_tool(self, fn, name, title, description, annotations):
        model, schema = _schema_for(fn)
        schema.pop("title", None)
        for prop in schema.get("properties", {}).values():
            prop.pop("title", None)
        self._tools[name or fn.__name__] = {
            "fn": fn, "model": model, "inputSchema": schema, "title": title,
            "description": description or inspect.getdoc(fn) or "",
            "annotations": annotations,
        }

    def resource(self, uri, name=None, title=None, description=None, mime_type=None):
        def deco(fn):
            self._resources[uri] = {
                "fn": fn, "uri": uri, "name": name or fn.__name__,
                "description": description or inspect.getdoc(fn) or "",
                "mimeType": mime_type or "text/plain",
                "template": "{" in uri,
            }
            return fn
        return deco

    def prompt(self, name=None, title=None, description=None):
        if callable(name):
            fn, name = name, None
            self._add_prompt(fn, None, None)
            return fn

        def deco(fn):
            self._add_prompt(fn, name, description)
            return fn
        return deco

    def _add_prompt(self, fn, name, description):
        sig = inspect.signature(fn)
        args = [{"name": p, "required": v.default is inspect.Parameter.empty}
                for p, v in sig.parameters.items()]
        self._prompts[name or fn.__name__] = {
            "fn": fn, "description": description or inspect.getdoc(fn) or "",
            "arguments": args}

    def run(self, transport="stdio", **kwargs):
        import _lab
        _lab.SERVERS.append(self)
        print(f"[workshop] MCP server '{self.name}' is running with "
              f"{len(self._tools)} tool(s), {len(self._resources)} resource(s), "
              f"{len(self._prompts)} prompt(s). The in-browser host is connected; "
              f"open the Inspector or Ask tabs.")

    # ------------------------------------------------------------ listings
    def _tool_list(self):
        out = []
        for n, t in self._tools.items():
            d = {"name": n, "description": t["description"], "inputSchema": t["inputSchema"]}
            if t["title"]:
                d["title"] = t["title"]
            if t["annotations"] is not None:
                d["annotations"] = t["annotations"].to_dict()
            out.append(d)
        return out

    def _resource_list(self):
        return [{"uri": r["uri"], "name": r["name"], "description": r["description"],
                 "mimeType": r["mimeType"]} for r in self._resources.values()
                if not r["template"]]

    def _template_list(self):
        return [{"uriTemplate": r["uri"], "name": r["name"],
                 "description": r["description"], "mimeType": r["mimeType"]}
                for r in self._resources.values() if r["template"]]

    def _prompt_list(self):
        return [{"name": n, "description": p["description"], "arguments": p["arguments"]}
                for n, p in self._prompts.items()]

    # ------------------------------------------------------------ protocol
    def handle(self, msg):
        """Answer one JSON-RPC 2.0 message, as the stdio transport would."""
        mid = msg.get("id")
        method = msg.get("method", "")
        params = msg.get("params") or {}
        if mid is None:  # a notification: no reply
            return None

        def ok(result):
            return {"jsonrpc": "2.0", "id": mid, "result": result}

        def err(code, message):
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}

        if method == "initialize":
            caps = {}
            if self._tools:
                caps["tools"] = {"listChanged": False}
            if self._resources:
                caps["resources"] = {"listChanged": False}
            if self._prompts:
                caps["prompts"] = {"listChanged": False}
            res = {"protocolVersion": PROTOCOL_VERSION, "capabilities": caps,
                   "serverInfo": {"name": self.name, "version": "0.1.0"}}
            if self.instructions:
                res["instructions"] = self.instructions
            return ok(res)
        if method == "ping":
            return ok({})
        if method == "tools/list":
            return ok({"tools": self._tool_list()})
        if method == "tools/call":
            return ok(self._call_tool(params.get("name"), params.get("arguments") or {}))
        if method == "resources/list":
            return ok({"resources": self._resource_list()})
        if method == "resources/templates/list":
            return ok({"resourceTemplates": self._template_list()})
        if method == "resources/read":
            uri = params.get("uri", "")
            for r in self._resources.values():
                kwargs = _match(r["uri"], uri)
                if kwargs is not None:
                    try:
                        value = r["fn"](**kwargs)
                    except Exception as e:  # noqa: BLE001
                        self._log(e)
                        return err(-32603, f"Error reading resource {uri}")
                    return ok({"contents": [{"uri": uri, "mimeType": r["mimeType"],
                                             "text": _to_text(value)}]})
            return err(-32002, f"Resource not found: {uri}")
        if method == "prompts/list":
            return ok({"prompts": self._prompt_list()})
        if method == "prompts/get":
            p = self._prompts.get(params.get("name"))
            if not p:
                return err(-32602, f"Unknown prompt: {params.get('name')}")
            try:
                text = p["fn"](**(params.get("arguments") or {}))
            except TypeError as e:
                return err(-32602, f"Bad prompt arguments: {e}")
            return ok({"description": p["description"],
                       "messages": [{"role": "user",
                                     "content": {"type": "text", "text": _to_text(text)}}]})
        return err(-32601, f"Method not found: {method}")

    def _log(self, e):
        line = f"{type(e).__name__}: {e}"
        self.server_log.append(line)
        import sys
        sys.stderr.write(f"[server log] {line}\n")

    def _call_tool(self, name, arguments):
        t = self._tools.get(name)
        if t is None:
            return {"content": [{"type": "text", "text": f"Unknown tool: {name}"}],
                    "isError": True}
        from pydantic import ValidationError
        try:
            args = t["model"].model_validate(arguments)
        except ValidationError as e:
            first = e.errors()[0]
            where = ".".join(str(x) for x in first.get("loc", ()))
            return {"content": [{"type": "text", "text":
                                 f"Input validation error: {where}: {first.get('msg')}"}],
                    "isError": True}
        try:
            value = t["fn"](**{k: getattr(args, k) for k in t["inputSchema"].get("properties", {})})
        except ToolError as e:
            return {"content": [{"type": "text", "text": str(e)}], "isError": True}
        except Exception as e:  # noqa: BLE001 - v2 hides unexpected errors from the model
            self._log(e)
            return {"content": [{"type": "text", "text": f"Error executing tool {name}"}],
                    "isError": True}
        result = {"content": [{"type": "text", "text": _to_text(value)}], "isError": False}
        if not isinstance(value, str):
            result["structuredContent"] = value if isinstance(value, dict) else {"result": value}
        return result


def _match(template, uri):
    if "{" not in template:
        return {} if template == uri else None
    pattern = "^" + re.sub(r"\\\{(\w+)\\\}", r"(?P<\1>[^/]+)", re.escape(template)) + "$"
    m = re.match(pattern, uri)
    return m.groupdict() if m else None


__all__ = ["MCPServer", "ToolError"]
