"""Workshop edition of the google-genai SDK.

Same names and call shapes as `pip install google-genai`, so code written
here runs unchanged on a laptop. Only the parts the workshop uses exist.
"""
import json
import os

from . import errors, types
from .types import (Content, FunctionCall, GenerateContentResponse, Part,
                    _config_to_request, _contents_to_list)

__version__ = "workshop"


def _raise_for(status, data):
    err = (data or {}).get("error", {}) if isinstance(data, dict) else {}
    message = err.get("message", "")
    st = err.get("status")
    if 400 <= status < 500:
        raise errors.ClientError(status, message, st, data)
    raise errors.ServerError(status, message, st, data)


class _Models:
    def __init__(self, client):
        self._c = client

    def generate_content(self, *, model, contents, config=None):
        import _lab
        body = {"contents": _contents_to_list(contents)}
        body.update(_config_to_request(config))
        name = model if model.startswith("models/") else f"models/{model}"
        status, data = _lab.request("POST", f"{name}:generateContent", body,
                                    self._c._key, self._c._timeout)
        if status >= 400:
            _raise_for(status, data)
        return GenerateContentResponse(data, config)

    def embed_content(self, *, model, contents, config=None):
        """Turn text into vectors. contents: a string or a list of strings."""
        import _lab
        texts = [contents] if isinstance(contents, str) else list(contents)
        texts = [t if isinstance(t, str) else (getattr(t, "text", None) or str(t)) for t in texts]
        name = model if model.startswith("models/") else f"models/{model}"
        extra = {}
        task = types._get(config, "task_type", "taskType") if config else None
        dim = types._get(config, "output_dimensionality", "outputDimensionality") if config else None
        if task:
            extra["taskType"] = task
        if dim:
            extra["outputDimensionality"] = dim
        body = {"requests": [dict({"model": name, "content": {"parts": [{"text": t}]}}, **extra)
                             for t in texts]}
        status, data = _lab.request("POST", f"{name}:batchEmbedContents", body,
                                    self._c._key, self._c._timeout)
        if status >= 400:
            _raise_for(status, data)
        return types.EmbedContentResponse(data)

    def count_tokens(self, *, model, contents, config=None):
        import _lab
        name = model if model.startswith("models/") else f"models/{model}"
        status, data = _lab.request("POST", f"{name}:countTokens",
                                    {"contents": _contents_to_list(contents)},
                                    self._c._key, self._c._timeout)
        if status >= 400:
            _raise_for(status, data)
        return types.CountTokensResponse(total_tokens=data.get("totalTokens"))

    def list(self, *, config=None):
        import _lab
        status, data = _lab.request("GET", "models?pageSize=200", None,
                                    self._c._key, self._c._timeout)
        if status >= 400:
            _raise_for(status, data)
        return [types.Model(m) for m in data.get("models", [])]


class Chat:
    """A chat session. It only keeps a list on your side and resends it."""

    def __init__(self, models, model, config=None, history=None):
        self._models = models
        self._model = model
        self._config = config
        self._history = []
        for h in history or []:
            self._history.append(h if isinstance(h, Content) else Content._from(h))

    def send_message(self, message, config=None):
        user = Content._from(_contents_to_list(message)[0])
        contents = [c.to_dict() for c in self._history] + [user.to_dict()]
        reply = self._models.generate_content(
            model=self._model, contents=contents, config=config or self._config)
        self._history.append(user)
        if reply.candidates and reply.candidates[0].content is not None:
            self._history.append(reply.candidates[0].content)
        return reply

    def get_history(self, curated=False):
        return list(self._history)


class _Chats:
    def __init__(self, client):
        self._c = client

    def create(self, *, model, config=None, history=None):
        return Chat(self._c.models, model, config, history)


class Client:
    def __init__(self, *, api_key=None, http_options=None, **kwargs):
        import _lab
        key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not key and not _lab.SIM["active"]:
            raise ValueError(
                "Missing key inputs argument! To use the Google AI API, provide "
                "(`api_key`) arguments, or set the GEMINI_API_KEY environment "
                "variable. [Workshop: add your key in Settings; it is passed to "
                "your program as GEMINI_API_KEY, never written into the code.]")
        self._key = key
        timeout = None
        if http_options is not None:
            timeout = getattr(http_options, "timeout", None)
            if isinstance(http_options, dict):
                timeout = http_options.get("timeout")
        self._timeout = timeout
        self.models = _Models(self)
        self.chats = _Chats(self)
