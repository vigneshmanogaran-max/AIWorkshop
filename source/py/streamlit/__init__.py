"""Workshop edition of Streamlit (a small subset, same spelling).

Like real Streamlit, your whole file runs top to bottom on every
interaction, and only st.session_state survives between runs. The lab
draws what your script produces in the App tab.
"""
import _lab

__version__ = "workshop"


class StopException(Exception):
    """Raised by st.stop(): ends this run quietly."""


class _State(dict):
    """st.session_state: a dict that also allows attribute access."""

    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError:
            raise AttributeError(f"st.session_state has no key {k!r}. "
                                 f"Did you forget to initialise it?") from None

    def __setattr__(self, k, v):
        self[k] = v

    def __delattr__(self, k):
        del self[k]


class _Secrets:
    """st.secrets: on a laptop it reads .streamlit/secrets.toml; here it
    holds your key from Settings, if you entered one."""

    def _data(self):
        key = _lab.ST.get("secret_key")
        return {"GEMINI_API_KEY": key} if key else None

    def __getitem__(self, k):
        d = self._data()
        if d is None:
            raise FileNotFoundError("No secrets found. On a laptop: create "
                                    ".streamlit/secrets.toml. In the lab: add your key in Settings.")
        return d[k]

    def get(self, k, default=None):
        d = self._data() or {}
        return d.get(k, default)

    def __contains__(self, k):
        return k in (self._data() or {})


session_state = _State()
secrets = _Secrets()


def _el(kind, **kw):
    el = dict(type=kind, **kw)
    _lab.ST["target"][-1].append(el)
    return el


def _text(*args):
    out = []
    for a in args:
        if hasattr(a, "to_string") and callable(a.to_string):
            out.append(a.to_string())
        else:
            out.append(str(a))
    return " ".join(out)


class _Container:
    def __init__(self, children):
        self._children = children

    def __enter__(self):
        _lab.ST["target"].append(self._children)
        return self

    def __exit__(self, *exc):
        _lab.ST["target"].pop()
        return False

    def _add(self, fn, *a, **kw):
        with self:
            return fn(*a, **kw)

    def write(self, *a, **kw):
        return self._add(write, *a, **kw)

    def markdown(self, *a, **kw):
        return self._add(markdown, *a, **kw)

    def caption(self, *a, **kw):
        return self._add(caption, *a, **kw)

    def code(self, *a, **kw):
        return self._add(code, *a, **kw)

    def error(self, *a, **kw):
        return self._add(error, *a, **kw)


def set_page_config(**kw):
    pass


def title(body, **kw):
    _el("title", text=str(body))


def header(body, **kw):
    _el("header", text=str(body))


def subheader(body, **kw):
    _el("subheader", text=str(body))


def write(*args, **kw):
    _el("markdown", text=_text(*args))


def markdown(body, **kw):
    _el("markdown", text=str(body))


def text(body, **kw):
    _el("text", text=str(body))


def caption(body, **kw):
    _el("caption", text=str(body))


def code(body, language="python", **kw):
    _el("code", text=str(body))


def divider():
    _el("divider")


def error(body, **kw):
    _el("alert", level="error", text=str(body))


def warning(body, **kw):
    _el("alert", level="warning", text=str(body))


def info(body, **kw):
    _el("alert", level="info", text=str(body))


def success(body, **kw):
    _el("alert", level="success", text=str(body))


def json(body, **kw):
    import json as _json
    _el("code", text=_json.dumps(body, indent=2, default=str))


def stop():
    raise StopException()


class _Spinner:
    def __init__(self, text):
        self.text = text

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def spinner(text="In progress..."):
    return _Spinner(text)


def chat_message(name, **kw):
    el = _el("chat", role=str(name), children=[])
    return _Container(el["children"])


def chat_input(placeholder="Your message", key=None, **kw):
    _lab.ST["chat_widget"] = {"placeholder": placeholder}
    value = _lab.ST["event"].get("chat")
    _lab.ST["event"]["chat"] = None  # a chat message is delivered once
    return value or None


def text_input(label, value="", key=None, placeholder=None, type="default", **kw):
    k = key or f"text:{label}"
    current = _lab.ST["widgets"].get(k, value)
    _el("text_input", label=str(label), key=k, value=current, placeholder=placeholder or "",
        password=(type == "password"))
    return current


def text_area(label, value="", key=None, **kw):
    k = key or f"area:{label}"
    current = _lab.ST["widgets"].get(k, value)
    _el("text_area", label=str(label), key=k, value=current)
    return current


def button(label, key=None, **kw):
    k = key or f"button:{label}"
    _el("button", label=str(label), key=k)
    return _lab.ST["event"].get("click") == k


class _Sidebar(_Container):
    pass


sidebar = _Container([])  # rebuilt each run by the lab
