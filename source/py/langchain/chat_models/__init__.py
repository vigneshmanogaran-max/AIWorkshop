def init_chat_model(model, model_provider=None, **kwargs):
    """'provider:model' -> a chat model object. One string switches provider."""
    provider, _, name = model.partition(":") if ":" in model else (model_provider or "", "", model)
    if not name:
        provider, name = model_provider or "google_genai", model
    if provider in ("google_genai", "google-genai", "gemini"):
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model=name, **kwargs)
    raise ValueError(f"Unable to use provider {provider!r} here. On a laptop, install its package "
                     f"(for example: pip install langchain-openai) and set its API key. The "
                     f"workshop lab only has google_genai.")
