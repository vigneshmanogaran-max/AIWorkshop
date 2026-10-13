"""Message types, same names as langchain_core.messages."""
import json


class BaseMessage:
    type = "base"

    def __init__(self, content="", **kw):
        self.content = content
        for k, v in kw.items():
            setattr(self, k, v)

    @property
    def text(self):
        if isinstance(self.content, str):
            return self.content
        return "".join(p.get("text", "") for p in self.content if isinstance(p, dict))

    def pretty_print(self):
        print(f"================ {self.type.title()} Message ================")
        if getattr(self, "tool_calls", None):
            for c in self.tool_calls:
                print(f"Tool call: {c['name']}({json.dumps(c['args'])})")
        if self.text:
            print(self.text)

    def __repr__(self):
        extra = f", tool_calls={self.tool_calls!r}" if getattr(self, "tool_calls", None) else ""
        return f"{type(self).__name__}(content={self.text[:60]!r}{extra})"


class HumanMessage(BaseMessage):
    type = "human"


class SystemMessage(BaseMessage):
    type = "system"


class AIMessage(BaseMessage):
    type = "ai"

    def __init__(self, content="", tool_calls=None, _raw=None, usage_metadata=None, **kw):
        super().__init__(content, **kw)
        self.tool_calls = tool_calls or []
        self._raw = _raw
        self.usage_metadata = usage_metadata


class ToolMessage(BaseMessage):
    type = "tool"

    def __init__(self, content="", tool_call_id=None, name=None, **kw):
        super().__init__(content, **kw)
        self.tool_call_id = tool_call_id
        self.name = name


def to_message(m):
    """Accept dicts like {"role": "user", "content": ...}, strings, or messages."""
    if isinstance(m, BaseMessage):
        return m
    if isinstance(m, str):
        return HumanMessage(m)
    if isinstance(m, tuple):
        m = {"role": m[0], "content": m[1]}
    role = m.get("role", "user")
    cls = {"user": HumanMessage, "human": HumanMessage, "system": SystemMessage,
           "assistant": AIMessage, "ai": AIMessage}.get(role, HumanMessage)
    return cls(m.get("content", ""))
