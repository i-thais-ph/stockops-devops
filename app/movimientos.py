"""Modulo 2: movimientos de inventario (entradas y salidas)."""
from flask import Blueprint, jsonify, request

from .db import obtener_bd
from .validacion import validar_movimiento

bp = Blueprint("movimientos", __name__, url_prefix="/api/movimientos")


def calcular_stock(stock_actual, tipo, cantidad):
    """Devuelve el nuevo stock o None si la salida deja el stock negativo."""
    if tipo == "entrada":
        return stock_actual + cantidad
    nuevo = stock_actual - cantidad
    if nuevo < 0:
        return None
    return nuevo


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
    nuevo = calcular_stock(producto["stock"], datos["tipo"], datos["cantidad"])
    if nuevo is None:
        return jsonify({"error": "Stock insuficiente", "stock": producto["stock"]}), 409
    bd.execute("UPDATE productos SET stock = ? WHERE id = ?", (nuevo, producto["id"]))
    cursor = bd.execute(
        "INSERT INTO movimientos (producto_id, tipo, cantidad) VALUES (?, ?, ?)",
        (producto["id"], datos["tipo"], datos["cantidad"]),
    )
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
