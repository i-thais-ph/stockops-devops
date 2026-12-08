"""Modulo 1: gestion de productos (CRUD)."""
import sqlite3

from flask import Blueprint, jsonify, request

from .db import obtener_bd
from .validacion import validar_producto

bp = Blueprint("productos", __name__, url_prefix="/api/productos")


def _normalizar_sku(sku):
    return sku.strip().upper()


def _fila_a_dict(fila):
    return {k: fila[k] for k in fila.keys()}


@bp.post("")
def crear():
    datos = request.get_json(silent=True)
    errores = validar_producto(datos)
    if errores:
        return jsonify({"errores": errores}), 400
    bd = obtener_bd()
    try:
        cursor = bd.execute(
            "INSERT INTO productos (sku, nombre, precio, stock, minimo) VALUES (?, ?, ?, ?, ?)",
            (_normalizar_sku(datos["sku"]), datos["nombre"].strip(), datos["precio"],
             datos.get("stock", 0), datos.get("minimo", 0)),
        )
        bd.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "El sku ya existe"}), 409
    fila = bd.execute("SELECT * FROM productos WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return jsonify(_fila_a_dict(fila)), 201


@bp.get("")
def listar():
    texto = request.args.get("q", "").strip()
    bd = obtener_bd()
    if texto:
        filas = bd.execute(
            "SELECT * FROM productos WHERE nombre LIKE ? OR sku LIKE ? ORDER BY id",
            (f"%{texto}%", f"%{texto}%"),
        ).fetchall()
    else:
        filas = bd.execute("SELECT * FROM productos ORDER BY id").fetchall()
    return jsonify([_fila_a_dict(f) for f in filas])


@bp.get("/<int:producto_id>")
def obtener(producto_id):
    fila = obtener_bd().execute("SELECT * FROM productos WHERE id = ?", (producto_id,)).fetchone()
    if fila is None:
        return jsonify({"error": "Producto no encontrado"}), 404
    return jsonify(_fila_a_dict(fila))


@bp.put("/<int:producto_id>")
def actualizar(producto_id):
    datos = request.get_json(silent=True)
    errores = validar_producto(datos)
    if errores:
        return jsonify({"errores": errores}), 400
    bd = obtener_bd()
    actual = bd.execute("SELECT * FROM productos WHERE id = ?", (producto_id,)).fetchone()
    if actual is None:
        return jsonify({"error": "Producto no encontrado"}), 404
    if "stock" in datos and datos["stock"] != actual["stock"]:
        return jsonify({"error": "El stock solo se modifica con movimientos"}), 400
    try:
        bd.execute(
            "UPDATE productos SET sku = ?, nombre = ?, precio = ?, minimo = ? WHERE id = ?",
            (_normalizar_sku(datos["sku"]), datos["nombre"].strip(), datos["precio"],
             datos.get("minimo", 0), producto_id),
        )
        bd.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "El sku ya existe"}), 409
    fila = bd.execute("SELECT * FROM productos WHERE id = ?", (producto_id,)).fetchone()
    return jsonify(_fila_a_dict(fila))


@bp.delete("/<int:producto_id>")
def eliminar(producto_id):
    bd = obtener_bd()
    if bd.execute("SELECT 1 FROM productos WHERE id = ?", (producto_id,)).fetchone() is None:
        return jsonify({"error": "Producto no encontrado"}), 404
    bd.execute("DELETE FROM movimientos WHERE producto_id = ?", (producto_id,))
    bd.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
    bd.commit()
    return "", 204
