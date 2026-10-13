"""Workshop edition of langchain-google-genai: ChatGoogleGenerativeAI over the
workshop Gemini SDK. Reads GOOGLE_API_KEY, then GEMINI_API_KEY, like the real one."""
import json
import os

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage, to_message


def _to_contents(messages):
    system, contents = [], []
    for m in messages:
        m = to_message(m)
        if isinstance(m, SystemMessage):
            system.append(m.text)
        elif isinstance(m, AIMessage):
            if m._raw:
                contents.append(m._raw)
            else:
                parts = [{"text": m.text}] if m.text else []
                parts += [{"functionCall": {"name": c["name"], "args": c["args"]}} for c in m.tool_calls]
                contents.append({"role": "model", "parts": parts or [{"text": ""}]})
        elif isinstance(m, ToolMessage):
            try:
                resp = json.loads(m.content) if isinstance(m.content, str) else m.content
            except ValueError:
                resp = m.content
            part = {"functionResponse": {"name": m.name, "response": resp if isinstance(resp, dict) else {"result": resp}}}
            if contents and contents[-1]["role"] == "user" and all("functionResponse" in p for p in contents[-1]["parts"]):
                contents[-1]["parts"].append(part)
            else:
                contents.append({"role": "user", "parts": [part]})
        else:
            contents.append({"role": "user", "parts": [{"text": m.text}]})
    return ("\n".join(system) or None), contents


class ChatGoogleGenerativeAI:
    def __init__(self, model="gemini-3.8-flash", temperature=None, google_api_key=None,
                 api_key=None, max_retries=None, **kw):
        self.model = model.replace("models/", "")
        self.temperature = temperature
        self._key = google_api_key or api_key
        self._tools = []

    def bind_tools(self, tools, **kw):
        bound = ChatGoogleGenerativeAI(self.model, self.temperature, self._key)
        bound._tools = list(tools)
        return bound

    def invoke(self, input, config=None, **kw):
        from google import genai
        from google.genai import types
        msgs = [HumanMessage(input)] if isinstance(input, str) else list(input)
        system, contents = _to_contents(msgs)
        decls = [types.FunctionDeclaration(name=t.name, description=t.description,
                                           parameters_json_schema=t.args_schema) for t in self._tools]
        cfg = types.GenerateContentConfig(
            system_instruction=system, temperature=self.temperature,
            tools=[types.Tool(function_declarations=decls)] if decls else None)
        key = self._key or os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
        client = genai.Client(api_key=key) if key else genai.Client()
        r = client.models.generate_content(model=self.model, contents=contents, config=cfg)
        calls = [{"name": c.name, "args": dict(c.args or {}), "id": c.id or f"call_{i}", "type": "tool_call"}
                 for i, c in enumerate(r.function_calls or [])]
        raw = r.candidates[0].content.to_dict() if r.candidates and r.candidates[0].content else None
        return AIMessage(r.text or "", tool_calls=calls, _raw=raw,
                         usage_metadata={"input_tokens": r.usage_metadata.prompt_token_count,
                                         "output_tokens": r.usage_metadata.candidates_token_count})
