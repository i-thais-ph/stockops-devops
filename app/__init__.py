"""StockOps: microservicio de inventario pensado para un flujo DevOps."""
import os

from flask import Flask, jsonify

from . import db, movimientos, productos, reportes, salud


def create_app(config=None):
    app = Flask(__name__)
    app.config["BASE_DE_DATOS"] = os.environ.get("STOCKOPS_DB", "stockops.db")
    app.config["CONTADOR"] = {"peticiones": 0}
    if config:
        app.config.update(config)

    @app.before_request
    def contar():
        app.config["CONTADOR"]["peticiones"] += 1

    @app.errorhandler(404)
    def no_encontrado(_error):
        return jsonify({"error": "Ruta no encontrada"}), 404

    @app.errorhandler(405)
    def metodo_no_permitido(_error):
        return jsonify({"error": "Metodo no permitido"}), 405

    app.teardown_appcontext(db.cerrar_bd)
    for modulo in (productos, movimientos, reportes, salud):
        app.register_blueprint(modulo.bp)
    db.iniciar_bd(app)
    return app
