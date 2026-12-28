from inventario import Inventario


def test_cambiar_y_guardar(tmp_path):
    archivo = tmp_path / "equipo.json"
    Inventario(archivo).cambiar("Arma")
    assert Inventario(archivo).equipo["Arma"] == "Espada"


def test_archivo_danado(tmp_path):
    archivo = tmp_path / "equipo.json"
    archivo.write_text("{roto")
    assert Inventario(archivo).equipo["Arma"] is None
