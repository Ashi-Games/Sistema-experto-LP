import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATA = RAIZ / "data"


def _leer(nombre):
    with open(DATA / nombre, encoding="utf-8") as f:
        return json.load(f)


def _guardar(nombre, registros):
    """Guarda un registro por línea, igual que el formato original."""
    filas = ",\n  ".join(json.dumps(r, ensure_ascii=False) for r in registros)
    (DATA / nombre).write_text(f"[\n  {filas}\n]\n", encoding="utf-8")


def cargar_candidatos():
    return _leer("candidatos.json")


def cargar_puestos():
    return _leer("puestos.json")


def guardar_candidatos(candidatos):
    _guardar("candidatos.json", candidatos)


def guardar_puestos(puestos):
    _guardar("puestos.json", puestos)
