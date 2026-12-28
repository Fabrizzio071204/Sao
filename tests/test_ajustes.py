from ajustes import Ajustes


def test_cambiar_y_guardar(tmp_path):
    archivo = tmp_path / "ajustes.json"
    Ajustes(archivo).cambiar("Sensibilidad")
    assert Ajustes(archivo).valor("Sensibilidad") == 0.7
