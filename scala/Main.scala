// Sin argumentos: menú interactivo con los datos de data/*.json
// Con --stdin: modo integración (lo usa Python)
@main def main(args: String*): Unit =
  if args.contains("--stdin") then Integracion.correr()
  else
    Datos.cargar() match
      case Right(repo) => Menu.correr(repo)
      case Left(error) => println(s"Error: $error (ejecuta desde la raíz del repo)")
