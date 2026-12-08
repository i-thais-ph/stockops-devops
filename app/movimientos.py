"""Modulo 2: movimientos de inventario (entradas y salidas)."""
from flask import Blueprint, jsonify, request

from .db import obtener_bd
from .validacion import validar_movimiento

bp = Blueprint("movimientos", __name__, url_prefix="/api/movimientos")


def aplicar_movimiento(bd, producto_id, tipo, cantidad):
    """Actualiza el stock en una sola sentencia SQL (atomica).

    Devuelve True si se aplico y False si una salida dejaria el stock negativo.
    """
    if tipo == "entrada":
        cursor = bd.execute("UPDATE productos SET stock = stock + ? WHERE id = ?",
                            (cantidad, producto_id))
    else:
        cursor = bd.execute("UPDATE productos SET stock = stock - ? WHERE id = ? AND stock >= ?",
                            (cantidad, producto_id, cantidad))
    return cursor.rowcount == 1


@bp.post("")
def registrar():
    datos = request.get_json(silent=True)
    errores = validar_movimiento(datos)
    if errores:
        return jsonify({"errores": errores}), 400
    bd = obtener_bd()
    producto = bd.execute("SELECT * FROM productos WHERE id = ?", (datos["producto_id"],)).fetchone()
    if producto is None:
        return jsonify({"error": "Producto no encontrado"}), 404
    if not aplicar_movimiento(bd, producto["id"], datos["tipo"], datos["cantidad"]):
        bd.rollback()
        actual = bd.execute("SELECT stock FROM productos WHERE id = ?", (producto["id"],)).fetchone()
        return jsonify({"error": "Stock insuficiente", "stock": actual["stock"]}), 409
    cursor = bd.execute(
        "INSERT INTO movimientos (producto_id, tipo, cantidad) VALUES (?, ?, ?)",
        (producto["id"], datos["tipo"], datos["cantidad"]),
    )
    nuevo = bd.execute("SELECT stock FROM productos WHERE id = ?", (producto["id"],)).fetchone()["stock"]
    bd.commit()
    return jsonify({"id": cursor.lastrowid, "producto_id": producto["id"],
                    "tipo": datos["tipo"], "cantidad": datos["cantidad"], "stock": nuevo}), 201


@bp.get("")
def listar():
    producto_id = request.args.get("producto_id", type=int)
    bd = obtener_bd()
    if producto_id is None:
        filas = bd.execute("SELECT * FROM movimientos ORDER BY id").fetchall()
    else:
        filas = bd.execute("SELECT * FROM movimientos WHERE producto_id = ? ORDER BY id",
                           (producto_id,)).fetchall()
    return jsonify([{k: f[k] for k in f.keys()} for f in filas])
