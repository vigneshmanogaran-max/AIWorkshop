"""Errors raised by the client, matching google.genai.errors."""


class APIError(Exception):
    def __init__(self, code, message="", status=None, response_json=None):
        self.code = code
        self.message = message
        self.status = status
        self.details = response_json
        super().__init__(f"{code} {status or ''}. {message}".strip())


class ClientError(APIError):
    """4xx: the request, the key, or the quota."""


class ServerError(APIError):
    """5xx: trouble on Google's side."""
