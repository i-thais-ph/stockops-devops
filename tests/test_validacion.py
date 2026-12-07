from app.validacion import validar_movimiento, validar_producto


def test_producto_valido_sin_errores():
    assert validar_producto({"sku": "A", "nombre": "X", "precio": 1, "stock": 0, "minimo": 0}) == []


def test_producto_no_objeto():
    assert validar_producto([1, 2]) == ["El cuerpo debe ser un objeto JSON"]


def test_producto_campos_vacios():
    errores = validar_producto({"sku": " ", "nombre": "", "precio": 0})
    assert len(errores) == 3


def test_producto_precio_negativo_o_texto():
    assert validar_producto({"sku": "A", "nombre": "X", "precio": -1})
    assert validar_producto({"sku": "A", "nombre": "X", "precio": "5"})


def test_producto_precio_booleano_no_es_numero():
    assert validar_producto({"sku": "A", "nombre": "X", "precio": True})


def test_producto_stock_y_minimo_invalidos():
    errores = validar_producto({"sku": "A", "nombre": "X", "precio": 1, "stock": -1, "minimo": 1.5})
    assert len(errores) == 2


def test_movimiento_valido():
    assert validar_movimiento({"producto_id": 1, "tipo": "entrada", "cantidad": 3}) == []


def test_movimiento_no_objeto():
    assert validar_movimiento("x") == ["El cuerpo debe ser un objeto JSON"]


def test_movimiento_datos_invalidos():
    errores = validar_movimiento({"producto_id": "1", "tipo": "otro", "cantidad": 0})
    assert len(errores) == 3


def test_movimiento_cantidad_negativa():
    assert validar_movimiento({"producto_id": 1, "tipo": "salida", "cantidad": -2})
