"""Prueba de mutacion simple: introduce defectos conocidos (mutantes) y comprueba
si la suite de pruebas los detecta. Eficacia de las pruebas = mutantes detectados / total.

Uso:  python scripts/mutacion.py
"""
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# (id, archivo, texto original, texto mutado, descripcion)
MUTANTES = [
    ("M01", "app/validacion.py", "return es_numero and 0 < valor <= LIMITE", "return es_numero and 0 <= valor <= LIMITE", "Acepta precio 0"),
    ("M02", "app/validacion.py", "return es_entero and minimo <= valor <= LIMITE", "return es_entero and minimo <= valor", "Sin limite superior en enteros"),
    ("M03", "app/validacion.py", '_entero_entre(datos.get("cantidad"), 1)', '_entero_entre(datos.get("cantidad"), 0)', "Acepta cantidad 0"),
    ("M04", "app/validacion.py", 'TIPOS_MOVIMIENTO = ("entrada", "salida")', 'TIPOS_MOVIMIENTO = ("entrada",)', "Rechaza las salidas"),
    ("M05", "app/movimientos.py", "AND stock >= ?", "AND stock > ?", "No permite vaciar el stock"),
    ("M06", "app/movimientos.py", "SET stock = stock + ?", "SET stock = stock - ?", "La entrada resta stock"),
    ("M07", "app/movimientos.py", '"Producto no encontrado"}), 404', '"Producto no encontrado"}), 400', "Codigo 400 en lugar de 404"),
    ("M08", "app/reportes.py", "WHERE stock <= minimo", "WHERE stock < minimo", "Bajo stock excluye el minimo exacto"),
    ("M09", "app/reportes.py", '* f["stock"]', '+ f["stock"]', "Valor total suma en vez de multiplicar"),
    ("M10", "app/productos.py", "sku.strip().upper()", "sku.strip()", "El sku distingue mayusculas"),
    ("M11", "app/productos.py", 'return "", 204', 'return "", 200', "DELETE responde 200"),
    ("M12", "app/productos.py", "nombre LIKE ? OR sku LIKE ?", "nombre LIKE ? AND sku LIKE ?", "Busqueda exige nombre y sku"),
    ("M13", "app/db.py", "sku TEXT NOT NULL UNIQUE", "sku TEXT NOT NULL", "Permite sku duplicado"),
    ("M14", "app/salud.py", '"bd": "no disponible"}), 503', '"bd": "no disponible"}), 500', "Health sin codigo 503"),
    ("M15", "app/__init__.py", '["peticiones"] += 1', '["peticiones"] += 2', "Contador cuenta doble"),
    ("M16", "app/productos.py", 'datos["stock"] != actual["stock"]', 'datos["stock"] == actual["stock"]', "Permite cambiar stock con PUT"),
]


def ejecutar_pruebas(carpeta):
    resultado = subprocess.run([sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider"],
                               cwd=carpeta, capture_output=True, text=True)
    return resultado.returncode


def main():
    with tempfile.TemporaryDirectory() as temporal:
        base = Path(temporal) / "base"
        shutil.copytree(RAIZ, base, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", "*.db"))
        if ejecutar_pruebas(base) != 0:
            print("La suite original debe pasar antes de mutar. Abortando.")
            return 1
        detectados = 0
        print(f"{'ID':<5}{'Resultado':<12}{'Mutante'}")
        inicio = time.time()
        for id_, archivo, viejo, nuevo, descripcion in MUTANTES:
            copia = Path(temporal) / id_
            shutil.copytree(base, copia)
            ruta = copia / archivo
            texto = ruta.read_text(encoding="utf-8")
            if viejo not in texto:
                print(f"{id_:<5}{'INVALIDO':<12}{descripcion} (no se encontro el texto a mutar)")
                continue
            ruta.write_text(texto.replace(viejo, nuevo, 1), encoding="utf-8")
            muerto = ejecutar_pruebas(copia) != 0
            detectados += muerto
            print(f"{id_:<5}{'DETECTADO' if muerto else 'SOBREVIVE':<12}{descripcion}")
        total = len(MUTANTES)
        print(f"\nMutantes detectados: {detectados} de {total} = {100 * detectados / total:.1f} %"
              f" (duracion {time.time() - inicio:.1f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
