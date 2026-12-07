import pytest

from app import create_app


@pytest.fixture()
def cliente(tmp_path):
    app = create_app({"BASE_DE_DATOS": str(tmp_path / "prueba.db"), "TESTING": True})
    return app.test_client()


@pytest.fixture()
def producto(cliente):
    respuesta = cliente.post("/api/productos", json={
        "sku": "P-001", "nombre": "Tornillo", "precio": 2.5, "stock": 10, "minimo": 5})
    return respuesta.get_json()
