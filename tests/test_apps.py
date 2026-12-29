import apps


def test_un_enlace_va_al_navegador(monkeypatch):
    vistos = []
    monkeypatch.setattr(apps.webbrowser, "open", lambda url: vistos.append(url) or True)
    assert apps.abrir("https://example.com")
    assert vistos == ["https://example.com"]
