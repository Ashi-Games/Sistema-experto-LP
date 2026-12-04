"""Análisis de resultados con pandas y numpy (ciencia de datos)."""
import json
from datetime import datetime

import numpy as np
import pandas as pd

from integracion.datos import DATA

RESULTADOS = DATA / "resultados.json"


def a_dataframe(evaluacion):
    """Convierte la evaluación (lista de puestos con filas) en un DataFrame plano."""
    filas = [
        {"puesto_id": b["puesto"]["id"], "puesto": b["puesto"]["nombre"], **f}
        for b in evaluacion
        for f in b["filas"]
    ]
    return pd.DataFrame(filas, columns=["puesto_id", "puesto", "id", "nombre", "puntaje", "scala", "prolog", "ok"])


def _por_puesto(df):
    salida = []
    for (pid, nombre), g in df.groupby(["puesto_id", "puesto"], sort=False):
        pts = g["puntaje"].to_numpy()            # arreglo numpy
        conteo = g["scala"].value_counts()
        salida.append({
            "id": pid,
            "nombre": nombre,
            "candidatos": int(pts.size),
            "promedio": round(float(np.mean(pts)), 1),
            "mediana": round(float(np.median(pts)), 1),
            "desviacion": round(float(np.std(pts)), 1),
            "maximo": int(np.max(pts)),
            "minimo": int(np.min(pts)),
            "mejor": g.loc[g["puntaje"].idxmax(), "nombre"],
            "aptos": int(conteo.get("Apto", 0)),
            "en_evaluacion": int(conteo.get("EnEvaluacion", 0)),
            "no_aptos": int(conteo.get("NoApto", 0)),
            "coincidencia": round(float(g["ok"].mean() * 100), 1),
        })
    return salida


def resumen(evaluacion):
    df = a_dataframe(evaluacion)
    if df.empty:
        return {"general": {"evaluaciones": 0}, "puestos": [], "matriz": {"puestos": [], "filas": []}, "mejor_puesto": []}

    # Matriz candidato x puesto (tabla dinámica)
    matriz = df.pivot_table(index="nombre", columns="puesto_id", values="puntaje", aggfunc="max", sort=False)

    # Mejor puesto para cada candidato
    mejores = df.loc[df.groupby("id", sort=False)["puntaje"].idxmax()].sort_values("puntaje", ascending=False)

    return {
        "general": {
            "evaluaciones": int(len(df)),
            "candidatos": int(df["id"].nunique()),
            "puestos": int(df["puesto_id"].nunique()),
            "promedio": round(float(df["puntaje"].mean()), 1),
            "desviacion": round(float(np.std(df["puntaje"].to_numpy())), 1),
            "coincidencia": round(float(df["ok"].mean() * 100), 1),
            "por_clasificacion": {k: int(v) for k, v in df["scala"].value_counts().items()},
        },
        "puestos": _por_puesto(df),
        "matriz": {
            "puestos": list(matriz.columns),
            "filas": [
                {"nombre": nombre, "puntajes": [None if pd.isna(v) else int(v) for v in fila]}
                for nombre, fila in matriz.iterrows()
            ],
        },
        "mejor_puesto": [
            {"nombre": r.nombre, "puesto": r.puesto, "puntaje": int(r.puntaje), "clasificacion": r.scala}
            for r in mejores.itertuples()
        ],
    }


def guardar(evaluacion, stats=None):
    """Guarda las evaluaciones y las estadísticas en data/resultados.json."""
    datos = {
        "generado": datetime.now().isoformat(timespec="seconds"),
        "evaluaciones": a_dataframe(evaluacion).to_dict(orient="records"),
        "estadisticas": stats or resumen(evaluacion),
    }
    RESULTADOS.write_text(json.dumps(datos, ensure_ascii=False, indent=2, default=_nativo), encoding="utf-8")
    return RESULTADOS


def _nativo(valor):
    """json no entiende los tipos de numpy: los pasa a tipos de Python."""
    if isinstance(valor, np.generic):
        return valor.item()
    raise TypeError(f"No serializable: {type(valor)}")
