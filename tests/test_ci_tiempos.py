import importlib.util
import sys
from pathlib import Path

ruta = Path(__file__).resolve().parent.parent / "scripts" / "ci_tiempos.py"
spec = importlib.util.spec_from_file_location("ci_tiempos", ruta)
ci = importlib.util.module_from_spec(spec)
sys.modules["ci_tiempos"] = ci
spec.loader.exec_module(ci)


def corrida(id_, creada, terminada, conclusion, rama="main"):
    return {"id": id_, "head_sha": "abcdef1234", "head_branch": rama, "conclusion": conclusion,
            "created_at": creada, "updated_at": terminada, "display_title": f"commit {id_}"}


EJECUCIONES = [
    corrida(1, "2026-12-08T10:00:00Z", "2026-12-08T10:01:00Z", "success"),
    corrida(2, "2026-12-08T10:10:00Z", "2026-12-08T10:10:40Z", "failure"),
    corrida(3, "2026-12-08T10:15:00Z", "2026-12-08T10:16:00Z", "success"),
    corrida(4, "2026-12-08T11:00:00Z", "2026-12-08T11:00:20Z", "failure"),
    corrida(5, "2026-12-08T11:05:00Z", "2026-12-08T11:05:50Z", "success"),
    corrida(6, "2026-12-08T11:10:00Z", "2026-12-08T11:10:05Z", "cancelled"),
]


def test_mttd_y_mttr_promedio():
    r = ci.calcular_metricas(EJECUCIONES)
    assert r["fallidas"] == 2 and r["ejecuciones"] == 5
    assert r["mttd_s"] == 30.0          # (40 + 20) / 2
    assert r["mttr_s"] == 325.0         # (320 + 330) / 2


def test_incidente_sin_reparacion():
    r = ci.calcular_metricas([corrida(1, "2026-12-08T10:00:00Z", "2026-12-08T10:00:30Z", "failure")])
    assert r["mttd_s"] == 30.0 and r["mttr_s"] is None


def test_la_reparacion_es_de_la_misma_rama():
    ejecuciones = [corrida(1, "2026-12-08T10:00:00Z", "2026-12-08T10:00:30Z", "failure", "dev"),
                   corrida(2, "2026-12-08T10:05:00Z", "2026-12-08T10:06:00Z", "success", "main")]
    assert ci.calcular_metricas(ejecuciones)["mttr_s"] is None


def test_sin_ejecuciones():
    r = ci.calcular_metricas([])
    assert r["mttd_s"] is None and r["fallidas"] == 0


def test_formato():
    assert ci.formato(None) == "sin dato"
    assert ci.formato(90) == "90 s (1.5 min)"
