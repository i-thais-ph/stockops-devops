"""Calcula metricas de proceso desde el historial de GitHub Actions.

- Tiempo de deteccion (MTTD): desde que se hace el push hasta que el pipeline reporta la falla
  (updated_at - created_at de una ejecucion fallida).
- Tiempo de reparacion (MTTR): desde que el pipeline reporta la falla hasta que una ejecucion
  posterior de la misma rama termina en verde.

Uso:
    python scripts/ci_tiempos.py --repo USUARIO/stockops-devops
    python scripts/ci_tiempos.py --archivo ejecuciones.json     # sin internet (JSON guardado)
"""
import argparse
import json
import os
import urllib.request
from datetime import datetime


def _fecha(texto):
    return datetime.strptime(texto, "%Y-%m-%dT%H:%M:%SZ")


def calcular_metricas(ejecuciones):
    """Recibe la lista 'workflow_runs' de la API y devuelve los incidentes y los promedios."""
    ordenadas = sorted((e for e in ejecuciones if e.get("conclusion") in ("success", "failure")),
                       key=lambda e: e["created_at"])
    incidentes = []
    for i, ejecucion in enumerate(ordenadas):
        if ejecucion["conclusion"] != "failure":
            continue
        fin_falla = _fecha(ejecucion["updated_at"])
        deteccion = (fin_falla - _fecha(ejecucion["created_at"])).total_seconds()
        reparacion = None
        for despues in ordenadas[i + 1:]:
            if despues["head_branch"] == ejecucion["head_branch"] and despues["conclusion"] == "success":
                reparacion = (_fecha(despues["updated_at"]) - fin_falla).total_seconds()
                break
        incidentes.append({"run": ejecucion["id"], "commit": ejecucion["head_sha"][:7],
                           "titulo": ejecucion.get("display_title", ""),
                           "deteccion_s": deteccion, "reparacion_s": reparacion})
    detecciones = [x["deteccion_s"] for x in incidentes]
    reparaciones = [x["reparacion_s"] for x in incidentes if x["reparacion_s"] is not None]
    return {
        "incidentes": incidentes,
        "mttd_s": sum(detecciones) / len(detecciones) if detecciones else None,
        "mttr_s": sum(reparaciones) / len(reparaciones) if reparaciones else None,
        "ejecuciones": len(ordenadas),
        "fallidas": len(incidentes),
    }


def descargar(repo, rama):
    url = f"https://api.github.com/repos/{repo}/actions/runs?per_page=100"
    if rama:
        url += f"&branch={rama}"
    peticion = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        peticion.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        return json.load(respuesta)["workflow_runs"]


def formato(segundos):
    return "sin dato" if segundos is None else f"{segundos:.0f} s ({segundos / 60:.1f} min)"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", help="usuario/repositorio en GitHub")
    parser.add_argument("--rama", default=None)
    parser.add_argument("--archivo", help="JSON con la lista de ejecuciones (alternativa a --repo)")
    argumentos = parser.parse_args()
    if argumentos.archivo:
        with open(argumentos.archivo, encoding="utf-8") as f:
            datos = json.load(f)
        ejecuciones = datos["workflow_runs"] if isinstance(datos, dict) else datos
    elif argumentos.repo:
        ejecuciones = descargar(argumentos.repo, argumentos.rama)
    else:
        parser.error("indica --repo o --archivo")
    resultado = calcular_metricas(ejecuciones)
    print(f"Ejecuciones: {resultado['ejecuciones']}  Fallidas: {resultado['fallidas']}")
    for x in resultado["incidentes"]:
        print(f"  run {x['run']} commit {x['commit']}  deteccion {formato(x['deteccion_s'])}"
              f"  reparacion {formato(x['reparacion_s'])}  {x['titulo']}")
    print(f"MTTD (tiempo medio de deteccion): {formato(resultado['mttd_s'])}")
    print(f"MTTR (tiempo medio de reparacion): {formato(resultado['mttr_s'])}")


if __name__ == "__main__":
    main()
