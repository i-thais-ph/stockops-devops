"""Modulo 4: observabilidad (salud, version y metricas para monitoreo)."""
import os

from flask import Blueprint, Response, current_app, jsonify

from .db import obtener_bd

bp = Blueprint("salud", __name__)

VERSION = os.environ.get("STOCKOPS_VERSION", "1.0.0")


@bp.get("/health")
def salud():
    try:
        obtener_bd().execute("SELECT 1").fetchone()
    except Exception:
        return jsonify({"estado": "error", "bd": "no disponible"}), 503
    return jsonify({"estado": "ok", "bd": "disponible", "version": VERSION})


@bp.get("/version")
def version():
    return jsonify({"servicio": "stockops", "version": VERSION})


@bp.get("/metrics")
def metricas():
    total = obtener_bd().execute("SELECT COUNT(*) FROM productos").fetchone()[0]
    lineas = [
        "# HELP stockops_peticiones_total Peticiones HTTP atendidas",
        "# TYPE stockops_peticiones_total counter",
        f"stockops_peticiones_total {current_app.config['CONTADOR']['peticiones']}",
        "# HELP stockops_productos Productos registrados",
        "# TYPE stockops_productos gauge",
        f"stockops_productos {total}",
    ]
    return Response("\n".join(lineas) + "\n", mimetype="text/plain")
