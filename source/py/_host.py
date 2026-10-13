"""A minimal MCP host with a Gemini model inside, for the Ask tab.

It does what Claude Desktop or Cursor do: connect to the server, read its
tool list, offer the tools to the model, run the calls the model asks for,
and hand the results back. Every protocol message is shown in the log.
"""
import json

import _lab
from google import genai
from google.genai import types

MAX_STEPS = 6


def _clean(schema):
    """Drop keys the Gemini schema reader does not need."""
    if isinstance(schema, dict):
        return {k: _clean(v) for k, v in schema.items() if k not in ("title",)}
    if isinstance(schema, list):
        return [_clean(v) for v in schema]
    return schema


class Host:
    def __init__(self, server):
        self.server = server

    def rpc(self, method, params=None):
        resp = _lab.direct_rpc(self.server, method, params, log=True)
        if resp and "error" in resp:
            raise RuntimeError(resp["error"]["message"])
        return (resp or {}).get("result", {})

    def ask(self, question, model):
        session = {"question": question, "calls": [], "answer": None}
        _lab.HOST_SESSIONS.append(session)
        _lab.emit("host", {"text": f"Connecting to '{self.server.name}'…"})
        self.rpc("initialize", {"protocolVersion": "2025-11-25",
                                "capabilities": {},
                                "clientInfo": {"name": "workshop-host", "version": "0.1"}})
        _lab.emit("rpc", {"dir": "host → server",
                          "msg": {"jsonrpc": "2.0", "method": "notifications/initialized"}})
        tools = self.rpc("tools/list").get("tools", [])
        decls = [types.FunctionDeclaration(
            name=t["name"], description=t.get("description", ""),
            parameters_json_schema=_clean(t.get("inputSchema", {"type": "object"})))
            for t in tools]
        _lab.emit("host", {"text": f"Offering {len(decls)} tool(s) to the model: "
                                   + ", ".join(t["name"] for t in tools)})
        config = types.GenerateContentConfig(
            system_instruction=(
                f"You are an assistant inside a host app connected to the MCP server "
                f"'{self.server.name}'. Use its tools for any facts they can provide. "
                f"If a tool returns an error, read the message, retry once if the "
                f"message tells you how, otherwise say plainly what is not "
                f"available. Never invent numbers or names. Answer in under 80 words."),
            tools=[types.Tool(function_declarations=decls)] if decls else None,
            temperature=0.2)
        client = genai.Client()
        contents = [{"role": "user", "parts": [{"text": question}]}]
        for step in range(1, MAX_STEPS + 1):
            reply = client.models.generate_content(model=model, contents=contents,
                                                   config=config)
            calls = reply.function_calls
            if not calls:
                answer = reply.text or "(the model returned no text)"
                session["answer"] = answer
                _lab.emit("answer", {"text": answer})
                return answer
            # Keep the model's turn exactly as sent (it may carry signatures).
            contents.append(reply.candidates[0].content.to_dict())
            parts = []
            for c in calls:
                _lab.emit("host", {"text": f"Model asks for {c.name}({json.dumps(c.args)})"})
                result = self.rpc("tools/call", {"name": c.name, "arguments": c.args or {}})
                text = "".join(x.get("text", "") for x in result.get("content", []))
                key = "error" if result.get("isError") else "result"
                session["calls"].append({"name": c.name, "args": c.args,
                                         "isError": bool(result.get("isError")),
                                         "text": text[:200]})
                fr = {"name": c.name, "response": {key: text}}
                if c.id:
                    fr["id"] = c.id
                parts.append({"functionResponse": fr})
            contents.append({"role": "user", "parts": parts})
        msg = f"Stopped after {MAX_STEPS} steps (the step limit)."
        _lab.emit("answer", {"text": msg})
        return msg
