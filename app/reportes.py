"""Modulo 3: reportes de inventario."""
from decimal import Decimal

from flask import Blueprint, jsonify

from .db import obtener_bd

bp = Blueprint("reportes", __name__, url_prefix="/api/reportes")


def valor_total(filas):
    """Suma precio * stock de una lista de filas."""
    total = sum(Decimal(str(f["precio"])) * f["stock"] for f in filas)
    return float(round(total, 2))


@bp.get("/bajo-stock")
def bajo_stock():
    filas = obtener_bd().execute(
        "SELECT id, sku, nombre, stock, minimo FROM productos WHERE stock <= minimo ORDER BY id"
    ).fetchall()
    return jsonify([{k: f[k] for k in f.keys()} for f in filas])


@bp.get("/valor")
def valor():
    filas = obtener_bd().execute("SELECT precio, stock FROM productos").fetchall()
    return jsonify({"productos": len(filas), "valor_total": valor_total(filas)})
