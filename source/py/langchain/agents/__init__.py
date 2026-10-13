"""create_agent: the same loop you wrote in LU10, packaged."""
import json

from langchain_core.messages import SystemMessage, ToolMessage, to_message

LAST = {"config": None}


class GraphRecursionError(RuntimeError):
    pass


class _Agent:
    def __init__(self, model, tools, system_prompt=None):
        self.model = model.bind_tools(tools) if tools else model
        self.tools = {t.name: t for t in tools}
        self.system_prompt = system_prompt

    def _steps(self, input, config):
        LAST["config"] = dict(config or {})
        limit = (config or {}).get("recursion_limit", 25)
        messages = [to_message(m) for m in input.get("messages", [])]
        steps = 0
        while True:
            steps += 1
            if steps > limit:
                raise GraphRecursionError(
                    f"Recursion limit of {limit} reached without hitting a stop condition. "
                    f"(The agent kept asking for tools; raise recursion_limit or improve the tools.)")
            prompt = ([SystemMessage(self.system_prompt)] if self.system_prompt else []) + messages
            ai = self.model.invoke(prompt)
            messages.append(ai)
            yield "model", [ai], messages
            if not ai.tool_calls:
                return
            steps += 1
            results = []
            for c in ai.tool_calls:
                t = self.tools.get(c["name"])
                try:
                    out = t.invoke(c["args"]) if t else {"error": f"unknown tool {c['name']}"}
                except Exception as e:  # noqa: BLE001
                    out = {"error": f"{type(e).__name__}: {e}"}
                content = out if isinstance(out, str) else json.dumps(out, default=str)
                results.append(ToolMessage(content, tool_call_id=c.get("id"), name=c["name"]))
            messages.extend(results)
            yield "tools", results, messages

    def invoke(self, input, config=None, **kw):
        messages = None
        for _, _, messages in self._steps(input, config):
            pass
        return {"messages": messages}

    def stream(self, input, config=None, stream_mode="updates", **kw):
        for node, new, messages in self._steps(input, config):
            if stream_mode == "values":
                yield {"messages": list(messages)}
            else:
                yield {node: {"messages": new}}


def create_agent(model, tools=None, system_prompt=None, **kwargs):
    if isinstance(model, str):
        from langchain.chat_models import init_chat_model
        model = init_chat_model(model)
    return _Agent(model, list(tools or []), system_prompt)
