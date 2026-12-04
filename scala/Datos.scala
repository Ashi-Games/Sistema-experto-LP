//> using dep com.lihaoyi::ujson:4.1.0

import java.nio.file.{Files, Path}
import scala.util.Try

// Lee data/*.json (los mismos que usa Python) para el menú interactivo.
object Datos:

  private def leer(ruta: String): List[ujson.Value] =
    ujson.read(Files.readString(Path.of(ruta))).arr.toList

  private def textos(v: ujson.Value): List[String] =
    v.arr.map(_.str.trim.toLowerCase).toList

  private def candidato(c: ujson.Value): Candidato =
    Candidato(c("id").str, c("nombre").str, c("anios_exp").num.toInt,
      Integracion.parseEstudios(c("estudios").str), c("nota").num.toInt, textos(c("habilidades")))

  private def puesto(p: ujson.Value): Puesto =
    Puesto(p("id").str, p("nombre").str, p("exp_min").num.toInt,
      Integracion.parseEstudios(p("estudios_min").str), p("nota_min").num.toInt, textos(p("requisitos")))

  def cargar(): Either[String, Repositorio] =
    Try {
      Repositorio(leer("data/candidatos.json").map(candidato), leer("data/puestos.json").map(puesto))
    }.toEither.left.map(e => s"No se pudieron leer los JSON de data/: ${e.getMessage}")
