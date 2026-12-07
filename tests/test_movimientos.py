from app.movimientos import calcular_stock


def test_calcular_stock_entrada_y_salida():
    assert calcular_stock(10, "entrada", 5) == 15
    assert calcular_stock(10, "salida", 4) == 6


def test_calcular_stock_salida_exacta_llega_a_cero():
    assert calcular_stock(5, "salida", 5) == 0


def test_calcular_stock_insuficiente():
    assert calcular_stock(3, "salida", 4) is None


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
