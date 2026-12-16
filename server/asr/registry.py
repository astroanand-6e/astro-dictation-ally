"""Backend lookup for the ASR server.

Deliberately separate from the desktop CLI's factory: importing that pulls in
`sounddevice`, `pynput` and `pyperclip`, none of which a headless HTTP server
needs — and each of which is one more thing to install before the server will
start on someone else's machine.

Backends are imported lazily, so selecting one never costs the import time or
the dependencies of the others.
"""

from importlib import import_module

from .base import ASRAdapter

# `"astro"` is the default the server falls back to when WISPR_HTTP_BACKEND is
# unset (serve_http.py), so it MUST stay pointed at the same model that
# `server/setup.sh` primes and that `HttpAsrBackend.hf_repo_id` in
# src-tauri/src/settings.rs advertises: the 4.8 GB code-switch model. It was
# briefly aliased to the 12B AEON research model, which nothing downloads on a
# fresh machine -- the server then blocked on an unprimed multi-gigabyte
# download inside its startup hook and never became healthy.
BACKENDS = {
    "astro": (".gemma_backend", "AstroGemmaAdapter"),
    "astro-12b": (".gemma_backend", "Gemma12BAeonAdapter"),
    "astro-gemma": (".gemma_backend", "Gemma12BAeonAdapter"),
    "astro-7b": (".gemma_backend", "AstroGemmaAdapter"),
    "gemma-12b-aeon": (".gemma_backend", "Gemma12BAeonAdapter"),
    "gemma-12b": (".gemma_backend", "Gemma12BAeonAdapter"),
    "gemma-4-12B-it-8bit": (".gemma_backend", "Gemma12BAdapter"),
    "gemma-e4b-4bit": (".gemma_backend", "GemmaE4B4bitAdapter"),
    "gemma-e4b": (".gemma_backend", "GemmaE4BAdapter"),
    "gemma-e2b": (".gemma_backend", "GemmaE2BAdapter"),
    "nemotron-streaming": (".nemotron_backend", "NemotronStreamingAdapter"),
    "nemotron": (".nemotron_backend", "NemotronStreamingAdapter"),
}


def make_adapter(backend: str, **kwargs) -> ASRAdapter:
    try:
        module_name, class_name = BACKENDS[backend]
    except KeyError:
        known = ", ".join(sorted(BACKENDS))
        raise SystemExit(f"Unknown backend {backend!r}. Available: {known}") from None
    module = import_module(module_name, package=__package__)
    return getattr(module, class_name)(**kwargs)
