"""Acceso a SQLite. La ruta se toma de la variable de entorno STOCKOPS_DB."""
import sqlite3

from flask import current_app, g

ESQUEMA = """
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT NOT NULL UNIQUE,
    nombre TEXT NOT NULL,
    precio REAL NOT NULL,
    stock INTEGER NOT NULL DEFAULT 0,
    minimo INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS movimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producto_id INTEGER NOT NULL REFERENCES productos(id),
    tipo TEXT NOT NULL,
    cantidad INTEGER NOT NULL,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def obtener_bd():
    if "bd" not in g:
        g.bd = sqlite3.connect(current_app.config["BASE_DE_DATOS"])
        g.bd.row_factory = sqlite3.Row
    return g.bd


def cerrar_bd(_error=None):
    bd = g.pop("bd", None)
    if bd is not None:
        bd.close()


def iniciar_bd(app):
    with app.app_context():
        obtener_bd().executescript(ESQUEMA)
        cerrar_bd()
