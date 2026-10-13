"""StateGraph: nodes, edges and conditional edges over a shared state."""
from langgraph.errors import GraphRecursionError
from langgraph.types import RUN, Command, Interrupt, _Pause

START = "__start__"
END = "__end__"


class StateGraph:
    def __init__(self, state_schema=None, **kw):
        self.state_schema = state_schema
        self.nodes = {}
        self.edges = {}        # src -> dst
        self.branches = {}     # src -> (route_fn, path_map)

    def add_node(self, name, fn=None, **kw):
        if fn is None:  # add_node(fn)
            name, fn = name.__name__, name
        if name in self.nodes:
            raise ValueError(f"Node {name!r} already present.")
        self.nodes[name] = fn
        return self

    def add_edge(self, start, end):
        if start in self.edges or start in self.branches:
            raise ValueError(f"{start!r} already has an outgoing edge.")
        self.edges[start] = end
        return self

    def add_conditional_edges(self, source, path, path_map=None):
        if isinstance(path_map, list):
            path_map = {p: p for p in path_map}
        self.branches[source] = (path, path_map)
        return self

    def set_entry_point(self, name):
        return self.add_edge(START, name)

    def compile(self, checkpointer=None, **kw):
        if START not in self.edges and START not in self.branches:
            raise ValueError("Graph must have an entrypoint: add at least one edge from START.")
        for src, dst in self.edges.items():
            for n in (src, dst):
                if n not in (START, END) and n not in self.nodes:
                    raise ValueError(f"Found edge to or from unknown node {n!r}.")
        return CompiledGraph(self, checkpointer)


class CompiledGraph:
    def __init__(self, g, checkpointer):
        self.g = g
        self.checkpointer = checkpointer
        self.trace = []  # node names, in the order they ran (handy for checks)

    def _next(self, node, state):
        if node in self.g.branches:
            fn, pmap = self.g.branches[node]
            label = fn(state)
            if pmap is None:
                return label
            if label not in pmap:
                raise ValueError(f"Route function returned {label!r}, which isn't one of {list(pmap)}.")
            return pmap[label]
        if node in self.g.edges:
            return self.g.edges[node]
        raise ValueError(f"Node {node!r} has no outgoing edge. Add an edge to END or another node.")

    def invoke(self, input, config=None, **kw):
        config = config or {}
        limit = config.get("recursion_limit", 25)
        thread = (config.get("configurable") or {}).get("thread_id")
        store = self.checkpointer.storage if self.checkpointer is not None else None
        RUN["checkpointer"] = self.checkpointer is not None and thread is not None
        if isinstance(input, Command):
            if store is None or thread not in store:
                raise ValueError("Nothing to resume: no paused run saved for this thread_id.")
            saved = store[thread]
            state, node = dict(saved["state"]), saved["node"]
            RUN["resume"] = [input.resume]
        else:
            state, node = dict(input), self._next(START, dict(input))
            RUN["resume"] = []
        steps = 0
        while node != END:
            steps += 1
            if steps > limit:
                raise GraphRecursionError(f"Recursion limit of {limit} reached without hitting a stop condition.")
            RUN["active"] = True
            try:
                update = self.g.nodes[node](state)
            except _Pause as p:
                if store is not None and thread is not None:
                    store[thread] = {"state": dict(state), "node": node}
                out = dict(state)
                out["__interrupt__"] = [Interrupt(p.value)]
                return out
            finally:
                RUN["active"] = False
            self.trace.append(node)
            if update:
                state.update(update)
            if store is not None and thread is not None:
                store[thread] = {"state": dict(state), "node": None}
            node = self._next(node, state)
        if store is not None and thread is not None:
            store.pop(thread, None)
        return state

    def get_graph(self):
        return self

    def draw_mermaid(self):
        lines = ["graph TD"]
        for s, d in self.g.edges.items():
            lines.append(f"  {s} --> {d}")
        for s, (fn, pmap) in self.g.branches.items():
            for label, d in (pmap or {}).items():
                lines.append(f"  {s} -- {label} --> {d}")
        return "\n".join(lines)
