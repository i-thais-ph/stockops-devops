"""Reglas de validacion puras (sin Flask ni base de datos), faciles de probar."""

TIPOS_MOVIMIENTO = ("entrada", "salida")


def validar_producto(datos):
    """Devuelve una lista de errores para los datos de un producto."""
    errores = []
    if not isinstance(datos, dict):
        return ["El cuerpo debe ser un objeto JSON"]
    sku = datos.get("sku")
    if not isinstance(sku, str) or not sku.strip():
        errores.append("sku es obligatorio")
    nombre = datos.get("nombre")
    if not isinstance(nombre, str) or not nombre.strip():
        errores.append("nombre es obligatorio")
    precio = datos.get("precio")
    if not _es_numero(precio) or precio <= 0:
        errores.append("precio debe ser un numero mayor que 0")
    stock = datos.get("stock", 0)
    if not _es_entero(stock) or stock < 0:
        errores.append("stock debe ser un entero mayor o igual que 0")
    minimo = datos.get("minimo", 0)
    if not _es_entero(minimo) or minimo < 0:
        errores.append("minimo debe ser un entero mayor o igual que 0")
    return errores


def validar_movimiento(datos):
    """Devuelve una lista de errores para los datos de un movimiento."""
    errores = []
    if not isinstance(datos, dict):
        return ["El cuerpo debe ser un objeto JSON"]
    if not _es_entero(datos.get("producto_id")):
        errores.append("producto_id debe ser un entero")
    if datos.get("tipo") not in TIPOS_MOVIMIENTO:
        errores.append("tipo debe ser 'entrada' o 'salida'")
    cantidad = datos.get("cantidad")
    if not _es_entero(cantidad) or cantidad <= 0:
        errores.append("cantidad debe ser un entero mayor que 0")
    return errores


def _es_numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _es_entero(valor):
    return isinstance(valor, int) and not isinstance(valor, bool)
