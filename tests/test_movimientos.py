import sqlite3

from app.db import ESQUEMA
from app.movimientos import aplicar_movimiento


def _bd_con_producto(stock):
    bd = sqlite3.connect(":memory:")
    bd.row_factory = sqlite3.Row
    bd.executescript(ESQUEMA)
    bd.execute("INSERT INTO productos (sku, nombre, precio, stock) VALUES ('A', 'A', 1, ?)", (stock,))
    return bd


def _stock(bd):
    return bd.execute("SELECT stock FROM productos WHERE id = 1").fetchone()["stock"]


def test_aplicar_entrada():
    bd = _bd_con_producto(10)
    assert aplicar_movimiento(bd, 1, "entrada", 5) is True
    assert _stock(bd) == 15


def test_aplicar_salida():
    bd = _bd_con_producto(10)
    assert aplicar_movimiento(bd, 1, "salida", 4) is True
    assert _stock(bd) == 6


def test_salida_exacta_llega_a_cero():
    bd = _bd_con_producto(5)
    assert aplicar_movimiento(bd, 1, "salida", 5) is True
    assert _stock(bd) == 0


def test_salida_insuficiente_no_cambia_stock():
    bd = _bd_con_producto(3)
    assert aplicar_movimiento(bd, 1, "salida", 4) is False
    assert _stock(bd) == 3


def test_registrar_entrada(cliente, producto):
    r = cliente.post("/api/movimientos", json={"producto_id": producto["id"], "tipo": "entrada", "cantidad": 5})
    assert r.status_code == 201 and r.get_json()["stock"] == 15


def test_registrar_salida(cliente, producto):
    r = cliente.post("/api/movimientos", json={"producto_id": producto["id"], "tipo": "salida", "cantidad": 10})
    assert r.status_code == 201 and r.get_json()["stock"] == 0


def test_salida_con_stock_insuficiente(cliente, producto):
    r = cliente.post("/api/movimientos", json={"producto_id": producto["id"], "tipo": "salida", "cantidad": 11})
    assert r.status_code == 409
    assert cliente.get(f"/api/productos/{producto['id']}").get_json()["stock"] == 10


def test_movimiento_invalido(cliente):
    r = cliente.post("/api/movimientos", json={"producto_id": 1, "tipo": "x", "cantidad": 0})
    assert r.status_code == 400


def test_movimiento_producto_inexistente(cliente):
    r = cliente.post("/api/movimientos", json={"producto_id": 99, "tipo": "entrada", "cantidad": 1})
    assert r.status_code == 404


def test_listar_movimientos(cliente, producto):
    for tipo in ("entrada", "salida"):
        cliente.post("/api/movimientos", json={"producto_id": producto["id"], "tipo": tipo, "cantidad": 1})
    assert len(cliente.get("/api/movimientos").get_json()) == 2
    assert len(cliente.get(f"/api/movimientos?producto_id={producto['id']}").get_json()) == 2
    assert cliente.get("/api/movimientos?producto_id=999").get_json() == []


def test_eliminar_producto_borra_movimientos(cliente, producto):
    cliente.post("/api/movimientos", json={"producto_id": producto["id"], "tipo": "entrada", "cantidad": 1})
    cliente.delete(f"/api/productos/{producto['id']}")
    assert cliente.get("/api/movimientos").get_json() == []
