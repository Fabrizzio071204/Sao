from voz import Comandos


def test_necesita_system_call_primero():
    c = Comandos({"crossing field": "Crossing Field"})
    assert c.interpretar("crossing field", 0) is None
    assert c.interpretar("system call", 1) == "menu"
    assert c.interpretar("crossing field", 5) == "Crossing Field"
    assert c.interpretar("crossing field", 6) is None
