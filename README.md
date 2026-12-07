# StockOps

Microservicio de inventario (Flask + SQLite) construido para practicar un flujo DevOps completo:
control de versiones, integracion continua, analisis estatico, pruebas con cobertura, contenedor Docker,
publicacion de la imagen y metricas de calidad.

## Ejecutar

    pip install -r requirements-dev.txt
    python run.py                  # http://localhost:5000/health
    pytest --cov=app --cov-branch  # pruebas y cobertura

    docker build -t stockops:local .
    docker run -d -p 5000:5000 --name stockops stockops:local

## API

| Metodo y ruta | Funcion |
|---|---|
| POST /api/productos | Crear producto |
| GET /api/productos?q= | Listar y buscar |
| GET, PUT, DELETE /api/productos/<id> | Consultar, actualizar, eliminar |
| POST /api/movimientos | Entrada o salida de stock |
| GET /api/movimientos?producto_id= | Historial |
| GET /api/reportes/bajo-stock | Productos en o bajo el minimo |
| GET /api/reportes/valor | Valor total del inventario |
| GET /health, /version, /metrics | Salud, version y metricas |

## Pipeline (.github/workflows/ci.yml)

1. flake8 (analisis estatico)  2. radon (falla si algun bloque tiene complejidad C o peor)
3. pytest con cobertura minima de 80 %  4. construir imagen Docker y probar /health
5. publicar la imagen en GHCR (solo en main)

## Scripts

- `scripts/mutacion.py`: prueba de mutacion (eficacia de las pruebas).
- `scripts/ci_tiempos.py`: MTTD y MTTR desde el historial de GitHub Actions.
- `scripts/estimacion.py`: estimacion de tres puntos, puntos de funcion y desviacion.

Desarrollado con apoyo de IA (Claude); ver docs/defectos.md.
