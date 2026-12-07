# Registro de defectos de StockOps

Defectos hallados antes de liberar (no hubo version en produccion). Origen: revision del codigo asistida por IA (Claude)
sobre la primera version (v0), y ejecucion de pruebas.

| ID | Defecto | Modulo | Gravedad | Hallado en | Correccion |
|----|---------|--------|----------|------------|------------|
| D1 | Condicion de carrera: dos salidas simultaneas leian el mismo stock y vendian mas unidades de las existentes (40 hilos con stock 10: las 40 salidas dieron 201 y el stock final fue 6) | Movimientos | Alta | Revision (confirmado con prueba) | `UPDATE ... SET stock = stock - ? WHERE id = ? AND stock >= ?` en una sola sentencia |
| D2 | `PUT /api/productos/<id>` permitia cambiar el stock directo, sin dejar movimiento (se pierde la trazabilidad) | Productos | Media | Revision | El stock solo cambia con movimientos; PUT con stock distinto responde 400 |
| D3 | Dinero calculado con `float` en el reporte de valor (riesgo de error de redondeo) | Reportes | Media | Revision | Suma con `Decimal` y redondeo a 2 decimales |
| D4 | El sku distinguia mayusculas (`p-001` y `P-001` eran productos distintos) | Productos | Baja | Revision | El sku se guarda en mayusculas |
| D5 | Rutas inexistentes y metodos no permitidos respondian HTML y no JSON | Nucleo | Baja | Revision | Manejadores de error 404 y 405 en JSON |
| D6 | El contador de `/metrics` vive en memoria de cada proceso: con varios procesos de gunicorn daria cifras parciales | Observabilidad | Baja | Revision | Mitigado: la imagen usa 1 proceso con 4 hilos. Queda como limitacion (la solucion es Prometheus client multiproceso) |
| D7 | Numeros enormes (por ejemplo stock de 10^30) provocaban `OverflowError` y respuesta 500 | Nucleo | Media | Pruebas | Limite superior de 1,000,000,000 en las validaciones; responde 400 |

Conteo: 7 defectos (1 Alta, 3 Media, 3 Baja). Hallados en revision: 6. Hallados en pruebas: 1. Hallados en produccion: 0.

D3 no se puede demostrar con una prueba que falle en la v0 (el redondeo a 2 decimales ocultaba el error en los casos
probados); se corrigio por prevencion.
