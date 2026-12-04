import re

from integracion.prolog_service import consultar_prolog
from integracion.scala_service import ejecutar_scala


def veredicto_prolog(inferencia, id_candidato):
    if id_candidato in inferencia["recomendado"]:
        return "Recomendado"
    if id_candidato in inferencia["en_evaluacion"]:
        return "EnEvaluacion"
    if id_candidato in inferencia["no_apto"]:
        return "NoApto"
    return "Apto"


def coinciden(scala, prolog):
    return scala == ("Apto" if prolog == "Recomendado" else prolog)


ESTUDIOS = {"tecnico": "técnico", "bachiller": "bachiller", "licenciado": "licenciado", "maestria": "maestría"}


def _anios(n):
    return f"{n} año" if n == "1" else f"{n} años"


def explicar(motivo):
    """Traduce un término de Prolog como 'experiencia(2,3)' a texto legible."""
    m = re.fullmatch(r"(\w+)\((.*)\)", motivo.strip())
    if not m:
        return motivo
    regla, args = m.group(1), [a.strip().strip("'") for a in m.group(2).split(",")]
    if regla == "experiencia" and len(args) == 2:
        return f"Experiencia: {_anios(args[0])} (pide {_anios(args[1])})"
    if regla == "estudios" and len(args) == 2:
        return f"Estudios: {ESTUDIOS.get(args[0], args[0])} (pide {ESTUDIOS.get(args[1], args[1])})"
    if regla == "nota" and len(args) == 2:
        return f"Nota de entrevista: {args[0]} (pide {args[1]})"
    if regla == "falta_habilidad":
        return f"Falta la habilidad: {m.group(2).strip().strip(chr(39))}"
    return motivo


def combinar(candidatos, puestos, resultados, inferencia):
    """Junta lo que devolvió Scala con lo que infirió Prolog, por puesto."""
    nombres = {c["id"]: c["nombre"] for c in candidatos}
    salida = []
    for p in puestos:
        filas = []
        for r in sorted((r for r in resultados if r["puesto"] == p["id"]), key=lambda r: -r["puntaje"]):
            prolog = veredicto_prolog(inferencia[p["id"]], r["candidato"])
            motivos = inferencia[p["id"]].get("motivos", {}).get(r["candidato"], [])
            filas.append({
                "id": r["candidato"],
                "nombre": nombres[r["candidato"]],
                "puntaje": r["puntaje"],
                "scala": r["clasificacion"],
                "prolog": prolog,
                "ok": coinciden(r["clasificacion"], prolog),
                "motivos": [explicar(m) for m in motivos],
            })
        salida.append({"puesto": p, "filas": filas})
    return salida


def evaluar_todo(candidatos, puestos):
    """Ejecuta Scala y Prolog y devuelve, por puesto, las filas ya comparadas."""
    resultados = ejecutar_scala(candidatos, puestos)
    inferencia = consultar_prolog(candidatos, puestos)
    return combinar(candidatos, puestos, resultados, inferencia)
