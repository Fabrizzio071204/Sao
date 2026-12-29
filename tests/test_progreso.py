from progreso import Progreso


def test_logro_cuenta_una_vez(tmp_path):
    archivo = tmp_path / "progreso.json"
    p = Progreso(archivo)
    assert p.lograr("abrir")
    assert p.lograr("abrir") is None
    p.lograr("voz")
    assert (Progreso(archivo).xp, Progreso(archivo).nivel) == (100, 2)
