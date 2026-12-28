from gestos import Gestos, Seleccion, anclar, pose


def mano(y=200, estirados=(True, False, False, False)):
    p = [(100, y + 200)] * 21
    p[9] = (100, y + 100)
    for tip, si in zip((8, 12, 16, 20), estirados):
        p[tip - 2] = (100, y + 100)
        p[tip] = (100, y if si else y + 150)
    return p


def test_poses():
    assert pose(mano(), 720) == "indice"
    assert pose(mano(estirados=(True,) * 4), 720) == "palma"
    assert pose(mano(estirados=(True, True, False, False)), 720) is None


def test_bajar_la_mano_abre():
    g = Gestos()
    acciones = [g.actualizar(mano(100 + i * 25), 720, i * 0.05, False) for i in range(8)]
    assert "abrir" in acciones


def test_mano_quieta_no_abre():
    g = Gestos()
    assert not any(g.actualizar(mano(), 720, i * 0.05, False) for i in range(30))


def test_seleccion_una_sola_vez():
    s = Seleccion(1.0)
    assert [s.actualizar("a", t) for t in (0, 0.5, 1.1, 1.5)] == [None, None, "a", None]


def test_menu_nunca_se_sale():
    for dedo in [(0, 0), (1279, 0), (0, 719), (1279, 719), (640, 360)]:
        x, y = anclar(dedo, 1280, 720)
        assert 50 <= x <= 1000 and 90 <= y <= 346
