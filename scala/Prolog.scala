import java.nio.file.{Files, Path}
import scala.io.Source
import scala.util.Try

object Prolog:
  private val archivo = "prolog/conocimiento.pl"
  private val hechos  = "prolog/hechos.pl"

  private def atomo(s: String): String =
    "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"

  private def est(e: Estudios): String = e.toString.toLowerCase

  // Reescribe prolog/hechos.pl con los datos actuales del menú
  // (mismo formato que integracion/generador.py)
  def generarHechos(repo: Repositorio): Either[String, Unit] =
    val cs = repo.candidatos
    val ps = repo.puestos
    val lineas =
      List("% Archivo generado (Python o menú de Scala). No editar a mano.", "") ++
      cs.map(c => s"candidato(${atomo(c.id)}, ${atomo(c.nombre)}, ${c.aniosExp}, ${atomo(est(c.estudios))}, ${c.nota}).") ++
      cs.flatMap(c => c.habilidades.map(h => s"habilidad(${atomo(c.id)}, ${atomo(h)}).")) ++
      ps.map(p => s"puesto(${atomo(p.id)}, ${atomo(p.nombre)}, ${p.expMin}, ${atomo(est(p.estudiosMin))}, ${p.notaMin}).") ++
      ps.flatMap(p => p.requisitos.map(r => s"requiere(${atomo(p.id)}, ${atomo(r)})."))
    Try(Files.writeString(Path.of(hechos), lineas.mkString("\n") + "\n")).toEither
      .map(_ => ())
      .left.map(e => s"No se pudo escribir $hechos: ${e.getMessage}")

  def consultar(relacion: String, idPuesto: String): Either[String, List[String]] =
    Try {
      val meta = s"forall($relacion(C,$idPuesto),(write(C),nl))"
      val pb = new ProcessBuilder("swipl", "-q", "-s", archivo, "-g", meta, "-t", "halt")
      pb.redirectError(ProcessBuilder.Redirect.INHERIT)
      val proc = pb.start()
      val fuente = Source.fromInputStream(proc.getInputStream)
      val salida = try fuente.getLines().map(_.trim).filter(_.nonEmpty).toList finally fuente.close()
      proc.waitFor()
      salida
    }.toEither.left.map(e => s"No se pudo ejecutar swipl: ${e.getMessage}")

  def candidatos(repo: Repositorio, relacion: String, idPuesto: String): Either[String, List[Candidato]] =
    consultar(relacion, idPuesto).map(ids => ids.flatMap(repo.buscarCandidato))

  def demo(repo: Repositorio): Unit =
    println("\n--- Consulta a Prolog ---")
    for p <- repo.puestos; rel <- List("recomendado", "en_evaluacion", "no_apto") do
      candidatos(repo, rel, p.id) match
        case Right(cs) => println(s"${p.nombre} | $rel: ${cs.map(_.nombre).mkString(", ")}")
        case Left(e)   => println(s"Error: $e")