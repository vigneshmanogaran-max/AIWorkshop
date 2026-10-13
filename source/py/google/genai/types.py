"""Request and response types, matching google.genai.types where used."""
import json


def _get(obj, *names, default=None):
    for n in names:
        if isinstance(obj, dict):
            if n in obj and obj[n] is not None:
                return obj[n]
        elif getattr(obj, n, None) is not None:
            return getattr(obj, n)
    return default


class _Simple:
    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)

    def __repr__(self):
        inner = ", ".join(f"{k}={v!r}" for k, v in vars(self).items()
                          if v is not None and not k.startswith("_"))
        return f"{type(self).__name__}({inner})"


# ------------------------------------------------------------------ parts
class FunctionCall(_Simple):
    def __init__(self, name=None, args=None, id=None):
        super().__init__(name=name, args=args or {}, id=id)


class FunctionResponse(_Simple):
    def __init__(self, name=None, response=None, id=None):
        super().__init__(name=name, response=response or {}, id=id)


class Part(_Simple):
    def __init__(self, text=None, function_call=None, function_response=None, **kw):
        super().__init__(text=text, function_call=function_call,
                         function_response=function_response)
        self._raw = kw.get("_raw")

    @classmethod
    def from_text(cls, *, text):
        return cls(text=text)

    @classmethod
    def from_function_response(cls, *, name, response):
        return cls(function_response=FunctionResponse(name=name, response=response))

    @classmethod
    def _from(cls, d):
        if isinstance(d, Part):
            return d
        if isinstance(d, str):
            return cls(text=d)
        fc = d.get("functionCall") or d.get("function_call")
        fr = d.get("functionResponse") or d.get("function_response")
        return cls(text=d.get("text"),
                   function_call=FunctionCall(**_fc_kwargs(fc)) if fc else None,
                   function_response=FunctionResponse(**_fc_kwargs(fr)) if fr else None,
                   _raw=d)

    def to_dict(self):
        if self._raw is not None:
            return self._raw
        if self.text is not None:
            return {"text": self.text}
        if self.function_call is not None:
            fc = self.function_call
            return {"functionCall": {"name": fc.name, "args": fc.args}}
        if self.function_response is not None:
            fr = self.function_response
            return {"functionResponse": {"name": fr.name, "response": fr.response}}
        return {}


def _fc_kwargs(d):
    if not isinstance(d, dict):
        d = vars(d)
    return {k: d.get(k) for k in ("name", "args", "response", "id") if k in d}


class Content(_Simple):
    def __init__(self, role="user", parts=None):
        super().__init__(role=role, parts=[Part._from(p) for p in (parts or [])])

    @classmethod
    def _from(cls, d):
        if isinstance(d, Content):
            return d
        return cls(role=d.get("role", "user"), parts=d.get("parts", []))

    def to_dict(self):
        return {"role": self.role, "parts": [p.to_dict() for p in self.parts]}


def _contents_to_list(contents):
    """Accept the same shapes as the real SDK and return API dicts."""
    if isinstance(contents, (str, Part)):
        contents = [contents]
    if isinstance(contents, (dict, Content)):
        contents = [contents]
    out, loose = [], []
    for c in contents:
        if isinstance(c, str) or isinstance(c, Part) or (
                isinstance(c, dict) and "role" not in c and "parts" not in c):
            loose.append(Part._from(c).to_dict())
            continue
        if loose:
            out.append({"role": "user", "parts": loose})
            loose = []
        if isinstance(c, Content):
            out.append(c.to_dict())
        else:
            out.append({"role": c.get("role", "user"),
                        "parts": [Part._from(p).to_dict() for p in c.get("parts", [])]})
    if loose:
        out.append({"role": "user", "parts": loose})
    return out


# ------------------------------------------------------------------ config
class HttpRetryOptions(_Simple):
    def __init__(self, attempts=None, **kw):
        super().__init__(attempts=attempts, **kw)


class HttpOptions(_Simple):
    def __init__(self, timeout=None, retry_options=None, **kw):
        super().__init__(timeout=timeout, retry_options=retry_options, **kw)


class ThinkingConfig(_Simple):
    pass


class FunctionDeclaration(_Simple):
    def __init__(self, name=None, description=None, parameters=None,
                 parameters_json_schema=None):
        super().__init__(name=name, description=description, parameters=parameters,
                         parameters_json_schema=parameters_json_schema)


class Tool(_Simple):
    def __init__(self, function_declarations=None):
        super().__init__(function_declarations=function_declarations or [])


class GenerateContentConfig(_Simple):
    def __init__(self, system_instruction=None, temperature=None, top_p=None,
                 max_output_tokens=None, response_mime_type=None,
                 response_schema=None, response_json_schema=None, tools=None,
                 http_options=None, thinking_config=None, stop_sequences=None,
                 seed=None, **kw):
        super().__init__(system_instruction=system_instruction, temperature=temperature,
                         top_p=top_p, max_output_tokens=max_output_tokens,
                         response_mime_type=response_mime_type,
                         response_schema=response_schema,
                         response_json_schema=response_json_schema, tools=tools,
                         http_options=http_options, thinking_config=thinking_config,
                         stop_sequences=stop_sequences, seed=seed)


def _schema_of(s):
    """Turn a Pydantic class, list[Class] or dict into a JSON schema."""
    try:
        from pydantic import BaseModel, TypeAdapter
    except ImportError:  # pragma: no cover
        BaseModel = TypeAdapter = None
    if isinstance(s, dict):
        return s
    if BaseModel and isinstance(s, type) and issubclass(s, BaseModel):
        return s.model_json_schema()
    if TypeAdapter:
        return TypeAdapter(s).json_schema()
    raise TypeError("response_schema must be a Pydantic class or a dict")


def _decl_to_dict(d):
    if isinstance(d, dict):
        return d
    out = {"name": d.name, "description": d.description or ""}
    if d.parameters_json_schema is not None:
        out["parametersJsonSchema"] = d.parameters_json_schema
    elif d.parameters is not None:
        out["parameters"] = d.parameters
    return out


def _config_to_request(config):
    if config is None:
        return {}
    g = lambda *n: _get(config, *n)  # noqa: E731
    body, gen = {}, {}
    si = g("system_instruction", "systemInstruction")
    if si is not None:
        if isinstance(si, str):
            body["systemInstruction"] = {"parts": [{"text": si}]}
        else:
            body["systemInstruction"] = _contents_to_list(si)[0]
    for py, api in [("temperature", "temperature"), ("top_p", "topP"),
                    ("max_output_tokens", "maxOutputTokens"),
                    ("response_mime_type", "responseMimeType"),
                    ("stop_sequences", "stopSequences"), ("seed", "seed")]:
        v = g(py, api)
        if v is not None:
            gen[api] = v
    rs = g("response_schema", "responseSchema")
    rjs = g("response_json_schema", "responseJsonSchema")
    if rs is not None:
        gen["responseJsonSchema"] = _schema_of(rs)
    elif rjs is not None:
        gen["responseJsonSchema"] = rjs
    if gen:
        body["generationConfig"] = gen
    tools = g("tools")
    if tools:
        body["tools"] = []
        for t in tools:
            decls = _get(t, "function_declarations", "functionDeclarations", default=[])
            body["tools"].append({"functionDeclarations": [_decl_to_dict(d) for d in decls]})
    return body


# ------------------------------------------------------------------ response
class UsageMetadata(_Simple):
    pass


class Candidate(_Simple):
    pass


class Model(_Simple):
    def __init__(self, d):
        super().__init__(name=d.get("name"), display_name=d.get("displayName"),
                         description=d.get("description"),
                         supported_actions=d.get("supportedGenerationMethods", []),
                         input_token_limit=d.get("inputTokenLimit"),
                         output_token_limit=d.get("outputTokenLimit"))


class GenerateContentResponse:
    def __init__(self, data, config=None):
        self._data = data
        self.candidates = []
        for c in data.get("candidates", []) or []:
            raw = c.get("content")
            content = None
            if raw:
                content = Content._from(raw)
                content.parts = [Part._from(p) for p in raw.get("parts", [])]
            self.candidates.append(Candidate(content=content,
                                             finish_reason=c.get("finishReason")))
        u = data.get("usageMetadata", {}) or {}
        self.usage_metadata = UsageMetadata(
            prompt_token_count=u.get("promptTokenCount"),
            candidates_token_count=u.get("candidatesTokenCount"),
            thoughts_token_count=u.get("thoughtsTokenCount"),
            total_token_count=u.get("totalTokenCount"))
        self.model_version = data.get("modelVersion")
        self.prompt_feedback = data.get("promptFeedback")
        self.parsed = None
        schema = _get(config, "response_schema", "responseSchema") if config else None
        if schema is not None and self.text:
            self.parsed = _parse(self.text, schema)
        elif config is not None and _get(config, "response_json_schema") and self.text:
            try:
                self.parsed = json.loads(self.text)
            except ValueError:
                self.parsed = None

    def _parts(self):
        if not self.candidates or self.candidates[0].content is None:
            return []
        return self.candidates[0].content.parts

    @property
    def text(self):
        texts = [p.text for p in self._parts()
                 if p.text is not None and not (p._raw or {}).get("thought")]
        return "".join(texts) if texts else None

    @property
    def function_calls(self):
        calls = [p.function_call for p in self._parts() if p.function_call]
        return calls or None

    def __repr__(self):
        return f"GenerateContentResponse(text={self.text!r})"


def _parse(text, schema):
    try:
        from pydantic import BaseModel, TypeAdapter
        if isinstance(schema, type) and issubclass(schema, BaseModel):
            return schema.model_validate_json(text)
        if isinstance(schema, dict):
            return json.loads(text)
        return TypeAdapter(schema).validate_json(text)
    except Exception:
        return None


# ------------------------------------------------------------------ embeddings
class EmbedContentConfig(_Simple):
    def __init__(self, task_type=None, output_dimensionality=None, title=None, **kw):
        super().__init__(task_type=task_type, output_dimensionality=output_dimensionality,
                         title=title)


class ContentEmbedding(_Simple):
    def __init__(self, values=None):
        super().__init__(values=list(values or []))


class EmbedContentResponse:
    def __init__(self, data):
        self.embeddings = [ContentEmbedding(e.get("values", []))
                           for e in data.get("embeddings", [])]

    def __repr__(self):
        return f"EmbedContentResponse({len(self.embeddings)} embeddings)"


class CountTokensResponse(_Simple):
    pass


class AutomaticFunctionCallingConfig(_Simple):
    """Accepted for compatibility. The workshop SDK never runs your
    functions for you: every call goes back to your code, as with disable=True."""
    def __init__(self, disable=None, maximum_remote_calls=None, **kw):
        super().__init__(disable=disable, maximum_remote_calls=maximum_remote_calls)
