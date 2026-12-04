"""Análisis de resultados con pandas y numpy (ciencia de datos)."""
import io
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
    return pd.DataFrame(filas, columns=["puesto_id", "puesto", "id", "nombre", "puntaje", "scala", "prolog", "ok", "motivos"])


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


def exportar(evaluacion, formato):
    """Devuelve (bytes, tipo MIME, nombre de archivo) en CSV o Excel."""
    df = a_dataframe(evaluacion)
    tabla = pd.DataFrame({
        "Puesto": df["puesto"],
        "Candidato": df["nombre"],
        "Puntaje": df["puntaje"],
        "Clasificación (Scala)": df["scala"],
        "Inferencia (Prolog)": df["prolog"],
        "Coinciden": df["ok"].map({True: "Sí", False: "No"}),
        "Motivos (Prolog)": df["motivos"].map(lambda m: "; ".join(m) if m else "Cumple todos los requisitos"),
    })
    fecha = datetime.now().strftime("%Y%m%d_%H%M")

    if formato == "csv":
        # utf-8-sig para que Excel muestre bien las tildes
        return tabla.to_csv(index=False).encode("utf-8-sig"), "text/csv", f"resultados_{fecha}.csv"

    if formato == "xlsx":
        por_puesto = pd.DataFrame(resumen(evaluacion)["puestos"]).rename(columns={
            "id": "Id", "nombre": "Puesto", "candidatos": "Candidatos", "promedio": "Promedio",
            "mediana": "Mediana", "desviacion": "Desviación", "maximo": "Máximo", "minimo": "Mínimo",
            "mejor": "Mejor candidato", "aptos": "Aptos", "en_evaluacion": "En evaluación",
            "no_aptos": "No aptos", "coincidencia": "Coincidencia (%)"})
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as libro:
            tabla.to_excel(libro, sheet_name="Evaluaciones", index=False)
            por_puesto.to_excel(libro, sheet_name="Por puesto", index=False)
            for hoja in libro.sheets.values():          # ancho de columnas automático
                for columna in hoja.columns:
                    ancho = max(len(str(c.value or "")) for c in columna) + 2
                    hoja.column_dimensions[columna[0].column_letter].width = min(ancho, 70)
        tipo = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        return buffer.getvalue(), tipo, f"resultados_{fecha}.xlsx"

    raise ValueError("Formato no válido: usa csv o xlsx")


def _nativo(valor):
    """json no entiende los tipos de numpy: los pasa a tipos de Python."""
    if isinstance(valor, np.generic):
        return valor.item()
    raise TypeError(f"No serializable: {type(valor)}")
