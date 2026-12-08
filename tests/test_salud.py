from unittest import mock

from app import create_app


def test_health_ok(cliente):
    r = cliente.get("/health")
    assert r.status_code == 200
    assert r.get_json()["estado"] == "ok"


def test_version(cliente):
    assert cliente.get("/version").get_json()["servicio"] == "stockops"


def test_metrics_cuenta_peticiones(cliente, producto):
    cliente.get("/health")
    texto = cliente.get("/metrics").get_data(as_text=True)
    assert "stockops_peticiones_total" in texto
    assert "stockops_productos 1" in texto


def test_health_error_si_falla_la_bd(tmp_path):
    app = create_app({"BASE_DE_DATOS": str(tmp_path / "x.db"), "TESTING": True})
    with mock.patch("app.salud.obtener_bd", side_effect=RuntimeError("bd caida")):
        r = app.test_client().get("/health")
    assert r.status_code == 503
    assert r.get_json()["estado"] == "error"


def test_metrics_valor_exacto_del_contador(cliente):
    cliente.get("/health")
    cliente.get("/version")
    texto = cliente.get("/metrics").get_data(as_text=True)
    assert "stockops_peticiones_total 3" in texto
