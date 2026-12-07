from app.reportes import valor_total


def test_valor_total_funcion():
    filas = [{"precio": 2.5, "stock": 4}, {"precio": 10, "stock": 1}]
    assert valor_total(filas) == 20.0


def test_valor_total_vacio():
    assert valor_total([]) == 0


def test_bajo_stock(cliente):
    cliente.post("/api/productos", json={"sku": "A", "nombre": "A", "precio": 1, "stock": 2, "minimo": 5})
    cliente.post("/api/productos", json={"sku": "B", "nombre": "B", "precio": 1, "stock": 9, "minimo": 5})
    cliente.post("/api/productos", json={"sku": "C", "nombre": "C", "precio": 1, "stock": 5, "minimo": 5})
    skus = [p["sku"] for p in cliente.get("/api/reportes/bajo-stock").get_json()]
    assert skus == ["A", "C"]


def test_valor_inventario(cliente, producto):
    datos = cliente.get("/api/reportes/valor").get_json()
    assert datos == {"productos": 1, "valor_total": 25.0}
