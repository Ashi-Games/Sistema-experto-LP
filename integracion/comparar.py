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


def combinar(candidatos, puestos, resultados, inferencia):
    """Junta lo que devolvió Scala con lo que infirió Prolog, por puesto."""
    nombres = {c["id"]: c["nombre"] for c in candidatos}
    salida = []
    for p in puestos:
        filas = []
        for r in sorted((r for r in resultados if r["puesto"] == p["id"]), key=lambda r: -r["puntaje"]):
            prolog = veredicto_prolog(inferencia[p["id"]], r["candidato"])
            filas.append({
                "id": r["candidato"],
                "nombre": nombres[r["candidato"]],
                "puntaje": r["puntaje"],
                "scala": r["clasificacion"],
                "prolog": prolog,
                "ok": coinciden(r["clasificacion"], prolog),
            })
        salida.append({"puesto": p, "filas": filas})
    return salida


def evaluar_todo(candidatos, puestos):
    """Ejecuta Scala y Prolog y devuelve, por puesto, las filas ya comparadas."""
    resultados = ejecutar_scala(candidatos, puestos)
    inferencia = consultar_prolog(candidatos, puestos)
    return combinar(candidatos, puestos, resultados, inferencia)
