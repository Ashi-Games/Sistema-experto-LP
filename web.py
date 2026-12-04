"""Interfaz web del sistema experto. Uso: py web.py  ->  http://localhost:8000"""
import json
import re
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from integracion.comparar import evaluar_todo
from integracion.datos import (RAIZ, cargar_candidatos, cargar_puestos,
                               guardar_candidatos, guardar_puestos)

PUERTO = 8000
WEB = RAIZ / "web"
TIPOS = {".html": "text/html", ".css": "text/css", ".js": "application/javascript"}
ESTUDIOS = ["tecnico", "bachiller", "licenciado", "maestria"]
SIN_PANDAS = "Falta pandas/numpy. Instala con: py -m pip install -r requirements.txt"

_cache = None              # resultado de la última evaluación (Scala + Prolog)
_lock = threading.Lock()   # una sola evaluación/escritura a la vez


def evaluar():
    global _cache
    with _lock:
        if _cache is None:
            _cache = evaluar_todo(cargar_candidatos(), cargar_puestos())
            try:
                from integracion import estadisticas
                estadisticas.guardar(_cache)          # data/resultados.json
            except ImportError:
                pass
        return _cache


def invalidar():
    global _cache
    _cache = None


# ---------- Validación ----------
def _siguiente_id(registros, prefijo):
    nums = [int(m.group(1)) for r in registros if (m := re.fullmatch(prefijo + r"(\d+)", r["id"]))]
    return f"{prefijo}{max(nums, default=0) + 1}"


def _entero(valor, campo, minimo, maximo):
    try:
        n = int(valor)
    except (TypeError, ValueError):
        raise ValueError(f"{campo} debe ser un número")
    if not minimo <= n <= maximo:
        raise ValueError(f"{campo} debe estar entre {minimo} y {maximo}")
    return n


def _texto(valor, campo):
    t = str(valor or "").strip()
    if not t or "|" in t:
        raise ValueError(f"Escribe un {campo} válido")
    return t


def _estudios(valor):
    e = str(valor or "").strip().lower()
    if e not in ESTUDIOS:
        raise ValueError("Estudios no válidos")
    return e


def _habilidades(valor, campo):
    if isinstance(valor, str):
        valor = valor.split(",")
    lista = []
    for h in valor or []:
        h = str(h).strip().lower()
        if h and h not in lista:          # sin repetidos
            lista.append(h)
    if not lista or any("|" in h for h in lista):
        raise ValueError(f"Escribe al menos una {campo}")
    return lista


def validar_candidato(d, candidatos):
    return {
        "id": _siguiente_id(candidatos, "c"),
        "nombre": _texto(d.get("nombre"), "nombre"),
        "anios_exp": _entero(d.get("anios_exp"), "Experiencia", 0, 60),
        "estudios": _estudios(d.get("estudios")),
        "nota": _entero(d.get("nota"), "Nota", 0, 100),
        "habilidades": _habilidades(d.get("habilidades"), "habilidad"),
    }


def validar_puesto(d, puestos):
    nombre = _texto(d.get("nombre"), "nombre de puesto")
    if any(p["nombre"].lower() == nombre.lower() for p in puestos):
        raise ValueError("Ya existe un puesto con ese nombre")
    return {
        "id": _siguiente_id(puestos, "p"),
        "nombre": nombre,
        "exp_min": _entero(d.get("exp_min"), "Experiencia mínima", 0, 40),
        "estudios_min": _estudios(d.get("estudios_min")),
        "nota_min": _entero(d.get("nota_min"), "Nota mínima", 0, 100),
        "requisitos": _habilidades(d.get("requisitos"), "habilidad requerida"),
    }


# ---------- Servidor ----------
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
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _cuerpo(self):
        largo = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(largo) or b"{}")

    def _intentar(self, accion):
        try:
            accion()
        except ValueError as e:
            self._json({"error": str(e)}, 400)
        except ImportError:
            self._json({"error": SIN_PANDAS}, 500)
        except Exception as e:  # Scala o Prolog fallaron
            self._json({"error": str(e)}, 500)

    def _estadisticas(self):
        from integracion import estadisticas
        self._json(estadisticas.resumen(evaluar()))

    def do_GET(self):
        ruta = self.path.split("?")[0]
        if ruta == "/api/datos":
            self._intentar(lambda: self._json({"candidatos": cargar_candidatos(), "puestos": cargar_puestos()}))
        elif ruta == "/api/evaluar":
            self._intentar(lambda: self._json(evaluar()))
        elif ruta == "/api/estadisticas":
            self._intentar(self._estadisticas)
        else:
            self._archivo("index.html" if ruta == "/" else ruta.lstrip("/"))

    def _registrar(self, cargar, validar, guardar):
        def accion():
            datos = self._cuerpo()
            with _lock:
                registros = cargar()
                nuevo = validar(datos, registros)
                guardar(registros + [nuevo])
                invalidar()
            self._json(nuevo, 201)
        self._intentar(accion)

    def _eliminar(self, id_, cargar, guardar, minimo=0):
        def accion():
            with _lock:
                registros = cargar()
                restantes = [r for r in registros if r["id"] != id_]
                if len(restantes) == len(registros):
                    raise ValueError(f"No existe {id_}")
                if len(restantes) < minimo:
                    raise ValueError("Debe quedar al menos un registro")
                guardar(restantes)
                invalidar()
            self._json({"eliminado": id_})
        self._intentar(accion)

    def do_POST(self):
        if self.path == "/api/candidatos":
            self._registrar(cargar_candidatos, validar_candidato, guardar_candidatos)
        elif self.path == "/api/puestos":
            self._registrar(cargar_puestos, validar_puesto, guardar_puestos)
        else:
            self._json({"error": "No encontrado"}, 404)

    def do_DELETE(self):
        m = re.fullmatch(r"/api/(candidatos|puestos)/(\w+)", self.path)
        if not m:
            return self._json({"error": "No encontrado"}, 404)
        if m.group(1) == "candidatos":
            self._eliminar(m.group(2), cargar_candidatos, guardar_candidatos)
        else:
            self._eliminar(m.group(2), cargar_puestos, guardar_puestos, minimo=1)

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
