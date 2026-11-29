"""P7.9: the web Fli fetch impersonates Safari by default (Chrome 120+ TLS stalled and failed with
curl 35 on the owner's network, 2026-11-29); FLI_IMPERSONATE overrides it."""

from types import SimpleNamespace

from cheapwings.config import Settings
from cheapwings.providers.fli import FliProvider
from cheapwings.providers.registry import default_registry


class RecordingSession:
    def __init__(self):
        self.kwargs = None

    def get(self, url, **kwargs):
        self.kwargs = kwargs
        return SimpleNamespace(status_code=200, headers={}, content=b"ok", text="ok")


def fetched_with(provider):
    session = RecordingSession()
    provider._get(session, "https://www.google.com/travel/flights?tfs=x")
    provider.blocking.close()
    return session.kwargs["impersonate"]


def test_default_impersonation_is_safari():
    assert fetched_with(FliProvider()) == "safari184"


def test_impersonation_is_configurable(monkeypatch):
    assert fetched_with(FliProvider(impersonate="chrome")) == "chrome"
    monkeypatch.setenv("FLI_IMPERSONATE", "chrome110")
    monkeypatch.setenv("ENABLED_PROVIDERS", "fli")
    settings = Settings.from_env()
    assert settings.fli_impersonate == "chrome110"
    fli = next(r.provider for r in default_registry(settings) if r.provider.provider_id == "fli")
    assert fetched_with(fli) == "chrome110"
