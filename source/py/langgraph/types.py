"""interrupt / Command / Interrupt, as in langgraph.types."""


class Interrupt:
    def __init__(self, value, id="interrupt-0"):
        self.value = value
        self.id = id

    def __repr__(self):
        return f"Interrupt(value={self.value!r})"


class Command:
    def __init__(self, resume=None, goto=None, update=None, graph=None):
        self.resume = resume
        self.goto = goto
        self.update = update


class _Pause(Exception):
    def __init__(self, value):
        self.value = value


RUN = {"resume": [], "active": False, "checkpointer": False}


def interrupt(value):
    """Pause the graph here and hand `value` to whoever is running it. When
    the run is resumed with Command(resume=x), this call returns x."""
    if not RUN["active"]:
        raise RuntimeError("interrupt() can only be called inside a running graph node.")
    if not RUN["checkpointer"]:
        raise ValueError("No checkpointer set. To pause and resume, compile with "
                         "checkpointer=InMemorySaver() and pass a thread_id in the config.")
    if RUN["resume"]:
        return RUN["resume"].pop(0)
    raise _Pause(value)
