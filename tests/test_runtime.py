from navimow2mqtt.runtime import build_identity


def test_build_identity_uses_safe_fallbacks(monkeypatch) -> None:
    monkeypatch.delenv("NAVIMOW_BUILD_DATE", raising=False)
    monkeypatch.delenv("NAVIMOW_GIT_COMMIT", raising=False)
    monkeypatch.setattr("navimow2mqtt.runtime.version", lambda _name: "0.7.1")
    version, build_date, commit = build_identity()
    assert version == "0.7.1"
    assert build_date == "unknown"
    assert commit == "unknown"


def test_build_identity_reads_build_environment(monkeypatch) -> None:
    monkeypatch.setenv("NAVIMOW_BUILD_DATE", "2026-09-10T17:30:42Z")
    monkeypatch.setenv("NAVIMOW_GIT_COMMIT", "14f0916abcdef")
    monkeypatch.setattr("navimow2mqtt.runtime.version", lambda _name: "0.7.1")
    assert build_identity() == ("0.7.1", "2026-09-10T17:30:42Z", "14f0916abcdef")
