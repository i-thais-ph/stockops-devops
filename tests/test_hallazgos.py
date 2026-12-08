"""Pruebas de regresion de los defectos hallados en la revision asistida por IA y en las pruebas."""
import threading

from app import create_app


def test_d1_salidas_concurrentes_no_venden_mas_stock_del_que_existe(tmp_path):
    app = create_app({"BASE_DE_DATOS": str(tmp_path / "carrera.db"), "TESTING": True})
    producto = app.test_client().post(
        "/api/productos", json={"sku": "A", "nombre": "A", "precio": 1, "stock": 10}).get_json()
    codigos = []

    def vender():
        r = app.test_client().post("/api/movimientos",
                                   json={"producto_id": producto["id"], "tipo": "salida", "cantidad": 1})
        codigos.append(r.status_code)

    hilos = [threading.Thread(target=vender) for _ in range(40)]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()
    final = app.test_client().get(f"/api/productos/{producto['id']}").get_json()["stock"]
    assert codigos.count(201) == 10
    assert final == 0


def test_d2_el_stock_no_se_puede_cambiar_con_put(cliente, producto):
    r = cliente.put(f"/api/productos/{producto['id']}",
                    json={"sku": "P-001", "nombre": "Tornillo", "precio": 2.5, "stock": 500, "minimo": 5})
    assert r.status_code == 400
    assert cliente.get(f"/api/productos/{producto['id']}").get_json()["stock"] == 10


def test_d3_valor_total_sin_error_de_punto_flotante():
    from app.reportes import valor_total
    assert valor_total([{"precio": 0.1, "stock": 3}, {"precio": 0.2, "stock": 3}]) == 0.9


def test_d4_sku_no_distingue_mayusculas(cliente, producto):
    r = cliente.post("/api/productos", json={"sku": "p-001", "nombre": "Otro", "precio": 1})
    assert r.status_code == 409


def test_d5_errores_en_json(cliente):
    r = cliente.get("/api/ruta-que-no-existe")
    assert r.status_code == 404 and r.is_json
    r = cliente.delete("/health")
    assert r.status_code == 405 and r.is_json


def test_d7_numeros_enormes_dan_400_y_no_500(cliente):
    r = cliente.post("/api/productos",
                     json={"sku": "B", "nombre": "B", "precio": 1, "stock": 10 ** 30})
    assert r.status_code == 400
