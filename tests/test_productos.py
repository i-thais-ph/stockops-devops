def test_crear_producto(cliente):
    r = cliente.post("/api/productos", json={"sku": "A-1", "nombre": " Cable ", "precio": 10})
    assert r.status_code == 201
    datos = r.get_json()
    assert datos["nombre"] == "Cable"
    assert datos["stock"] == 0 and datos["minimo"] == 0


def test_crear_producto_invalido(cliente):
    r = cliente.post("/api/productos", json={"sku": "", "nombre": "X", "precio": -1})
    assert r.status_code == 400
    assert len(r.get_json()["errores"]) == 2


def test_crear_producto_sin_json(cliente):
    assert cliente.post("/api/productos", data="no es json").status_code == 400


def test_sku_duplicado(cliente, producto):
    r = cliente.post("/api/productos", json={"sku": "P-001", "nombre": "Otro", "precio": 1})
    assert r.status_code == 409


def test_listar_y_buscar(cliente, producto):
    cliente.post("/api/productos", json={"sku": "Q-9", "nombre": "Tuerca", "precio": 1})
    assert len(cliente.get("/api/productos").get_json()) == 2
    encontrados = cliente.get("/api/productos?q=tuer").get_json()
    assert [p["sku"] for p in encontrados] == ["Q-9"]


def test_obtener_producto(cliente, producto):
    r = cliente.get(f"/api/productos/{producto['id']}")
    assert r.status_code == 200 and r.get_json()["sku"] == "P-001"


def test_obtener_inexistente(cliente):
    assert cliente.get("/api/productos/999").status_code == 404


def test_actualizar_producto(cliente, producto):
    r = cliente.put(f"/api/productos/{producto['id']}",
                    json={"sku": "P-001", "nombre": "Tornillo 2", "precio": 3, "stock": 10, "minimo": 1})
    assert r.status_code == 200
    assert r.get_json()["nombre"] == "Tornillo 2"


def test_actualizar_invalido(cliente, producto):
    r = cliente.put(f"/api/productos/{producto['id']}", json={"sku": "P-001"})
    assert r.status_code == 400


def test_actualizar_inexistente(cliente):
    r = cliente.put("/api/productos/999", json={"sku": "Z", "nombre": "Z", "precio": 1})
    assert r.status_code == 404


def test_actualizar_sku_duplicado(cliente, producto):
    otro = cliente.post("/api/productos", json={"sku": "P-002", "nombre": "B", "precio": 1}).get_json()
    r = cliente.put(f"/api/productos/{otro['id']}", json={"sku": "P-001", "nombre": "B", "precio": 1})
    assert r.status_code == 409


def test_eliminar_producto(cliente, producto):
    assert cliente.delete(f"/api/productos/{producto['id']}").status_code == 204
    assert cliente.get(f"/api/productos/{producto['id']}").status_code == 404


def test_eliminar_inexistente(cliente):
    assert cliente.delete("/api/productos/999").status_code == 404
