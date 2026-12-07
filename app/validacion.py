"""Reglas de validacion puras (sin Flask ni base de datos), faciles de probar."""

TIPOS_MOVIMIENTO = ("entrada", "salida")
LIMITE = 1_000_000_000  # evita desbordar el entero de SQLite


def validar_producto(datos):
    """Devuelve una lista de errores para los datos de un producto."""
    if not isinstance(datos, dict):
        return ["El cuerpo debe ser un objeto JSON"]
    errores = []
    if not _texto_valido(datos.get("sku")):
        errores.append("sku es obligatorio")
    if not _texto_valido(datos.get("nombre")):
        errores.append("nombre es obligatorio")
    if not _numero_positivo(datos.get("precio")):
        errores.append("precio debe ser un numero mayor que 0 y no exceder el limite")
    if not _entero_entre(datos.get("stock", 0), 0):
        errores.append("stock debe ser un entero entre 0 y el limite")
    if not _entero_entre(datos.get("minimo", 0), 0):
        errores.append("minimo debe ser un entero entre 0 y el limite")
    return errores


def validar_movimiento(datos):
    """Devuelve una lista de errores para los datos de un movimiento."""
    if not isinstance(datos, dict):
        return ["El cuerpo debe ser un objeto JSON"]
    errores = []
    if not _entero_entre(datos.get("producto_id"), 1):
        errores.append("producto_id debe ser un entero")
    if datos.get("tipo") not in TIPOS_MOVIMIENTO:
        errores.append("tipo debe ser 'entrada' o 'salida'")
    if not _entero_entre(datos.get("cantidad"), 1):
        errores.append("cantidad debe ser un entero mayor que 0 y no exceder el limite")
    return errores


def _texto_valido(valor):
    return isinstance(valor, str) and bool(valor.strip())


def _numero_positivo(valor):
    es_numero = isinstance(valor, (int, float)) and not isinstance(valor, bool)
    return es_numero and 0 < valor <= LIMITE


def _entero_entre(valor, minimo):
    es_entero = isinstance(valor, int) and not isinstance(valor, bool)
    return es_entero and minimo <= valor <= LIMITE
