import time

from integracion.comparar import combinar
from integracion.datos import cargar_candidatos, cargar_puestos
from integracion.prolog_service import consultar_prolog
from integracion.scala_service import ejecutar_scala

LINEA = "-" * 62


def mostrar_estadisticas(evaluacion):
    try:
        from integracion import estadisticas
    except ImportError:
        print("\n(Estadísticas omitidas: instala pandas y numpy con  py -m pip install -r requirements.txt)")
        return

    print("\n[4/4] Python: estadísticas con pandas + numpy...")
    stats = estadisticas.resumen(evaluacion)
    g = stats["general"]

    print("\n" + "=" * 62)
    print("ESTADÍSTICAS")
    print("=" * 62)
    print(f"Evaluaciones: {g['evaluaciones']}   Promedio general: {g['promedio']}   "
          f"Coincidencia Scala/Prolog: {g['coincidencia']}%")
    print(f"\n{'Puesto':<24}{'Prom':>6}{'Med':>6}{'Desv':>6}{'Máx':>5}{'Mín':>5}  Mejor")
    for p in stats["puestos"]:
        print(f"{p['nombre'][:23]:<24}{p['promedio']:>6}{p['mediana']:>6}{p['desviacion']:>6}"
              f"{p['maximo']:>5}{p['minimo']:>5}  {p['mejor']}")

    print("\nMejor puesto para cada candidato:")
    for m in stats["mejor_puesto"]:
        print(f"  {m['nombre']:<10} -> {m['puesto']} ({m['puntaje']} pts, {m['clasificacion']})")

    ruta = estadisticas.guardar(evaluacion, stats)
    print(f"\nResultados guardados en {ruta.relative_to(ruta.parent.parent)}")


def main():
    print("=" * 62)
    print("SISTEMA EXPERTO DE SELECCIÓN DE CANDIDATOS")
    print("Python + Scala + Prolog")
    print("=" * 62)

    print("\n[1/4] Python: leyendo datos...")
    candidatos = cargar_candidatos()
    puestos = cargar_puestos()
    print(f"      {len(candidatos)} candidatos, {len(puestos)} puestos")

    print("[2/4] Scala: calculando puntajes y clasificación (puede tardar unos segundos)...")
    t0 = time.time()
    resultados = ejecutar_scala(candidatos, puestos)
    print(f"      {len(resultados)} evaluaciones en {time.time() - t0:.1f} s")

    print("[3/4] Prolog: aplicando reglas de inferencia...")
    inferencia = consultar_prolog(candidatos, puestos)

    evaluacion = combinar(candidatos, puestos, resultados, inferencia)
    for bloque in evaluacion:
        p = bloque["puesto"]
        print(f"\n{LINEA}\nPUESTO: {p['nombre']} ({p['id']})\n{LINEA}")
        print(f"{'Candidato':<10}{'Pts':>5}  {'Scala':<13}{'Prolog':<14}OK")
        for f in bloque["filas"]:
            print(f"{f['nombre']:<10}{f['puntaje']:>5}  {f['scala']:<13}{f['prolog']:<14}{'si' if f['ok'] else 'NO'}")
            if f["motivos"]:                       # módulo de explicación (Prolog)
                print(f"{'':<17}-> " + "; ".join(f["motivos"]))

    mostrar_estadisticas(evaluacion)
    print("\nProceso terminado.")


if __name__ == "__main__":
    main()
