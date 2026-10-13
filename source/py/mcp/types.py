"""Protocol types used by the workshop (subset of mcp.types)."""


class ToolAnnotations:
    """Hints a host can show: how risky is this tool?"""

    def __init__(self, title=None, read_only_hint=None, destructive_hint=None,
                 idempotent_hint=None, open_world_hint=None, **kw):
        self.title = title
        self.read_only_hint = kw.get("readOnlyHint", read_only_hint)
        self.destructive_hint = kw.get("destructiveHint", destructive_hint)
        self.idempotent_hint = kw.get("idempotentHint", idempotent_hint)
        self.open_world_hint = kw.get("openWorldHint", open_world_hint)

    def to_dict(self):
        d = {"title": self.title, "readOnlyHint": self.read_only_hint,
             "destructiveHint": self.destructive_hint,
             "idempotentHint": self.idempotent_hint,
             "openWorldHint": self.open_world_hint}
        return {k: v for k, v in d.items() if v is not None}

    def __repr__(self):
        return f"ToolAnnotations({self.to_dict()})"
