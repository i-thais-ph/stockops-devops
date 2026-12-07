"""Calculos de estimacion de StockOps: tres puntos (PERT), puntos de funcion y analoga.

Uso:  python scripts/estimacion.py
      python scripts/estimacion.py --analogo-horas 10 --analogo-endpoints 3 --reales 2,3,2,1,1,4
"""
import argparse
import math

# Modulo: (optimista, pesimista, mas probable del autor, mas probable del asistente de IA) en horas
MODULOS = {
    "Nucleo y validacion": (1.0, 3.0, 2.0, 1.0),
    "Productos": (1.5, 4.5, 3.0, 2.0),
    "Movimientos": (1.0, 4.0, 2.5, 1.5),
    "Reportes": (0.5, 2.0, 1.0, 1.0),
    "Observabilidad": (0.5, 2.0, 1.0, 1.0),
    "Pipeline CI/CD y Docker": (1.5, 6.0, 4.0, 2.0),
}

# Puntos de funcion (IFPUG simplificado): (nombre, tipo, complejidad, puntos)
FUNCIONES = [
    ("Productos", "ILF", "Baja", 7), ("Movimientos", "ILF", "Baja", 7),
    ("Crear producto", "EI", "Baja", 3), ("Actualizar producto", "EI", "Baja", 3),
    ("Eliminar producto", "EI", "Baja", 3), ("Registrar movimiento", "EI", "Baja", 3),
    ("Listar y buscar productos", "EQ", "Baja", 3), ("Obtener producto", "EQ", "Baja", 3),
    ("Listar movimientos", "EQ", "Baja", 3), ("Reporte de bajo stock", "EQ", "Baja", 3),
    ("Health", "EQ", "Baja", 3), ("Version", "EQ", "Baja", 3),
    ("Valor del inventario", "EO", "Baja", 4), ("Metricas", "EO", "Baja", 4),
]

# 14 caracteristicas generales del sistema, calificadas de 0 a 5 por el autor
CGS = {
    "Comunicacion de datos": 4, "Procesamiento distribuido": 3, "Rendimiento": 2,
    "Configuracion muy utilizada": 2, "Tasa de transacciones": 2, "Entrada de datos en linea": 3,
    "Eficiencia del usuario final": 2, "Actualizacion en linea": 3, "Procesamiento complejo": 2,
    "Reutilizacion": 2, "Facilidad de instalacion": 4, "Facilidad de operacion": 4,
    "Multiples sitios": 1, "Facilidad de cambio": 4,
}


def pert(optimista, probable, pesimista):
    return (optimista + 4 * probable + pesimista) / 6, (pesimista - optimista) / 6


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--analogo-horas", type=float, help="horas reales del proyecto analogo")
    parser.add_argument("--analogo-endpoints", type=int, help="endpoints del proyecto analogo")
    parser.add_argument("--reales", help="horas reales por modulo, en el orden de la tabla, separadas por coma")
    a = parser.parse_args()

    print("== Juicio de expertos + tres puntos (horas) ==")
    print(f"{'Modulo':<26}{'O':>5}{'M(aut)':>8}{'M(IA)':>7}{'M':>6}{'P':>5}{'E':>7}{'sigma':>7}")
    total_e, var = 0.0, 0.0
    esperados = []
    for nombre, (o, p, m_autor, m_ia) in MODULOS.items():
        m = (m_autor + m_ia) / 2
        e, sigma = pert(o, m, p)
        esperados.append(e)
        total_e += e
        var += sigma ** 2
        print(f"{nombre:<26}{o:>5.1f}{m_autor:>8.1f}{m_ia:>7.1f}{m:>6.2f}{p:>5.1f}{e:>7.2f}{sigma:>7.2f}")
    sigma_total = math.sqrt(var)
    print(f"{'TOTAL':<26}{'':>31}{total_e:>7.2f}{sigma_total:>7.2f}")
    print(f"Rango aproximado al 95 %: {total_e - 1.96 * sigma_total:.1f} a {total_e + 1.96 * sigma_total:.1f} h")

    print("\n== Puntos de funcion ==")
    puntos = {}
    for _, tipo, _, pts in FUNCIONES:
        puntos[tipo] = puntos.get(tipo, 0) + pts
    for tipo, pts in puntos.items():
        print(f"{tipo}: {pts}")
    pfsa = sum(puntos.values())
    suma_cgs = sum(CGS.values())
    vaf = 0.65 + 0.01 * suma_cgs
    pfa = pfsa * vaf
    print(f"PF sin ajustar: {pfsa}   suma CGS: {suma_cgs}   VAF: {vaf:.2f}   PF ajustados: {pfa:.1f}")
    print(f"Horas por PF implicitas en la estimacion PERT: {total_e / pfa:.2f}")

    if a.analogo_horas and a.analogo_endpoints:
        endpoints = 12
        horas = a.analogo_horas / a.analogo_endpoints * endpoints
        print(f"\n== Estimacion analoga ==\n{a.analogo_horas / a.analogo_endpoints:.2f} h por endpoint x {endpoints} = {horas:.1f} h")

    if a.reales:
        reales = [float(x) for x in a.reales.split(",")]
        print("\n== Desviacion de tiempo (real contra estimado) ==")
        for (nombre, _), e, r in zip(MODULOS.items(), esperados, reales):
            print(f"{nombre:<26}estimado {e:>5.2f}  real {r:>5.2f}  desviacion {100 * (r - e) / e:>+7.1f} %")
        print(f"{'TOTAL':<26}estimado {total_e:>5.2f}  real {sum(reales):>5.2f}  "
              f"desviacion {100 * (sum(reales) - total_e) / total_e:>+7.1f} %")
        print(f"Horas reales por PF: {sum(reales) / pfa:.2f}")


if __name__ == "__main__":
    main()
