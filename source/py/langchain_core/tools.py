"""@tool: turn a Python function into a tool, from its name, hints and docstring."""
import inspect
import json
import typing


class StructuredTool:
    def __init__(self, fn, name=None, description=None):
        from pydantic import create_model
        self.func = fn
        self.name = name or fn.__name__
        self.description = description or inspect.getdoc(fn) or ""
        if not self.description:
            raise ValueError(f"Function {fn.__name__} must have a docstring if description "
                             f"not provided. (The docstring is what the model reads.)")
        sig = inspect.signature(fn)
        try:
            hints = typing.get_type_hints(fn)
        except Exception:
            hints = {}
        fields = {p: (hints.get(p, typing.Any), ... if v.default is inspect.Parameter.empty else v.default)
                  for p, v in sig.parameters.items()}
        self.args_model = create_model(f"{self.name}_args", **fields)
        schema = self.args_model.model_json_schema()
        schema.pop("title", None)
        for prop in schema.get("properties", {}).values():
            prop.pop("title", None)
        self.args_schema = schema

    @property
    def args(self):
        return self.args_schema.get("properties", {})

    def invoke(self, input, config=None):
        if isinstance(input, dict) and "args" in input and "name" in input:
            input = input["args"]
        if not isinstance(input, dict):
            input = {next(iter(self.args), "input"): input}
        args = self.args_model.model_validate(input)
        return self.func(**{k: getattr(args, k) for k in self.args})

    def __call__(self, *a, **kw):
        return self.func(*a, **kw)

    def __repr__(self):
        return f"StructuredTool(name={self.name!r}, args={json.dumps(self.args)})"


def tool(*args, **kwargs):
    if args and callable(args[0]):
        return StructuredTool(args[0])
    name = args[0] if args and isinstance(args[0], str) else kwargs.get("name")

    def deco(fn):
        return StructuredTool(fn, name=name, description=kwargs.get("description"))
    return deco


BaseTool = StructuredTool
