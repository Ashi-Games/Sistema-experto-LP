"""Interfaz web del sistema experto. Uso: py web.py  ->  http://localhost:8000"""
import json
import re
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from integracion.comparar import evaluar_todo
from integracion.datos import RAIZ, cargar_candidatos, cargar_puestos, guardar_candidatos

PUERTO = 8000
WEB = RAIZ / "web"
TIPOS = {".html": "text/html", ".css": "text/css", ".js": "application/javascript"}
ESTUDIOS = ["tecnico", "bachiller", "licenciado", "maestria"]

_cache = None              # resultado de la última evaluación (Scala + Prolog)
_lock = threading.Lock()   # una sola evaluación/escritura a la vez


def evaluar():
    global _cache
    with _lock:
        if _cache is None:
            _cache = evaluar_todo(cargar_candidatos(), cargar_puestos())
        return _cache


def _siguiente_id(candidatos):
    nums = [int(m.group(1)) for c in candidatos if (m := re.fullmatch(r"c(\d+)", c["id"]))]
    return f"c{max(nums, default=0) + 1}"


def _entero(valor, campo, minimo, maximo):
    try:
        n = int(valor)
    except (TypeError, ValueError):
        raise ValueError(f"{campo} debe ser un número")
    if not minimo <= n <= maximo:
        raise ValueError(f"{campo} debe estar entre {minimo} y {maximo}")
    return n


def validar_candidato(d, candidatos):
    nombre = str(d.get("nombre", "")).strip()
    if not nombre or "|" in nombre:
        raise ValueError("Escribe un nombre válido")
    estudios = str(d.get("estudios", "")).strip().lower()
    if estudios not in ESTUDIOS:
        raise ValueError("Estudios no válidos")
    habs = d.get("habilidades", [])
    if isinstance(habs, str):
        habs = habs.split(",")
    habs = [h.strip().lower() for h in habs if str(h).strip()]
    if not habs or any("|" in h for h in habs):
        raise ValueError("Escribe al menos una habilidad")
    return {
        "id": _siguiente_id(candidatos),
        "nombre": nombre,
        "anios_exp": _entero(d.get("anios_exp"), "Experiencia", 0, 60),
        "estudios": estudios,
        "nota": _entero(d.get("nota"), "Nota", 0, 100),
        "habilidades": habs,
    }


class Manejador(BaseHTTPRequestHandler):

    def _json(self, datos, codigo=200):
        cuerpo = json.dumps(datos, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _archivo(self, nombre):
        ruta = (WEB / nombre).resolve()
        if ruta.parent != WEB.resolve() or not ruta.is_file() or ruta.suffix not in TIPOS:
            return self._json({"error": "No encontrado"}, 404)
        cuerpo = ruta.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", TIPOS[ruta.suffix] + "; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _intentar(self, accion):
        try:
            accion()
        except ValueError as e:
            self._json({"error": str(e)}, 400)
        except Exception as e:  # Scala o Prolog fallaron
            self._json({"error": str(e)}, 500)

    def do_GET(self):
        ruta = self.path.split("?")[0]
        if ruta == "/api/datos":
            self._intentar(lambda: self._json({"candidatos": cargar_candidatos(), "puestos": cargar_puestos()}))
        elif ruta == "/api/evaluar":
            self._intentar(lambda: self._json(evaluar()))
        else:
            self._archivo("index.html" if ruta == "/" else ruta.lstrip("/"))

    def do_POST(self):
        if self.path != "/api/candidatos":
            return self._json({"error": "No encontrado"}, 404)

        def registrar():
            global _cache
            largo = int(self.headers.get("Content-Length", 0))
            datos = json.loads(self.rfile.read(largo) or b"{}")
            with _lock:
                candidatos = cargar_candidatos()
                nuevo = validar_candidato(datos, candidatos)
                guardar_candidatos(candidatos + [nuevo])
                _cache = None
            self._json(nuevo, 201)

        self._intentar(registrar)

    def do_DELETE(self):
        m = re.fullmatch(r"/api/candidatos/(\w+)", self.path)
        if not m:
            return self._json({"error": "No encontrado"}, 404)

        def eliminar():
            global _cache
            with _lock:
                candidatos = cargar_candidatos()
                restantes = [c for c in candidatos if c["id"] != m.group(1)]
                if len(restantes) == len(candidatos):
                    raise ValueError("Ese candidato no existe")
                guardar_candidatos(restantes)
                _cache = None
            self._json({"eliminado": m.group(1)})

        self._intentar(eliminar)

    def log_message(self, formato, *args):
        print(f"  {self.command} {self.path} -> {args[1] if len(args) > 1 else ''}")


def main():
    servidor = ThreadingHTTPServer(("127.0.0.1", PUERTO), Manejador)
    url = f"http://localhost:{PUERTO}"
    print(f"Sistema experto web en {url}  (Ctrl+C para detener)")
    webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")


if __name__ == "__main__":
    main()
