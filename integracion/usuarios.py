"""Usuarios del sistema (clases y herencia) con contraseñas cifradas.

Agregar o cambiar un usuario:
    py -m integracion.usuarios agregar <usuario> <rol: admin|evaluador> "<Nombre>"
"""
import getpass
import hashlib
import hmac
import json
import secrets
import sys

from integracion.datos import DATA

ARCHIVO = DATA / "usuarios.json"
ITERACIONES = 200_000


def cifrar(clave, sal=None):
    """PBKDF2-SHA256: nunca se guarda la contraseña, solo su hash con sal."""
    sal = sal or secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", clave.encode("utf-8"), bytes.fromhex(sal), ITERACIONES)
    return sal, h.hex()


class Usuario:
    """Usuario base: puede ver la evaluación y las estadísticas."""
    rol = "evaluador"
    puede_editar = False

    def __init__(self, usuario, nombre, sal, hash_clave):
        self.usuario = usuario
        self.nombre = nombre
        self._sal = sal
        self._hash = hash_clave

    def verificar(self, clave):
        _, h = cifrar(clave, self._sal)
        return hmac.compare_digest(h, self._hash)

    def publico(self):
        return {"usuario": self.usuario, "nombre": self.nombre, "rol": self.rol, "puede_editar": self.puede_editar}

    def a_dict(self):
        return {"usuario": self.usuario, "nombre": self.nombre, "rol": self.rol, "sal": self._sal, "hash": self._hash}

    def __repr__(self):
        return f"{type(self).__name__}({self.usuario!r})"


class Administrador(Usuario):
    """Hereda de Usuario y además puede registrar y eliminar datos."""
    rol = "admin"
    puede_editar = True


CLASES = {cls.rol: cls for cls in (Usuario, Administrador)}


def crear(usuario, clave, rol, nombre):
    sal, h = cifrar(clave)
    return CLASES[rol](usuario, nombre, sal, h)


def _guardar(usuarios):
    filas = ",\n  ".join(json.dumps(u.a_dict(), ensure_ascii=False) for u in usuarios.values())
    ARCHIVO.write_text(f"[\n  {filas}\n]\n", encoding="utf-8")


def cargar_usuarios():
    """Devuelve {usuario: objeto}. Si no hay archivo, crea los usuarios por defecto."""
    if not ARCHIVO.exists():
        por_defecto = [crear("admin", "admin123", "admin", "Administrador"),
                       crear("evaluador", "eval123", "evaluador", "Evaluador")]
        _guardar({u.usuario: u for u in por_defecto})
    registros = json.loads(ARCHIVO.read_text(encoding="utf-8"))
    return {r["usuario"]: CLASES[r["rol"]](r["usuario"], r["nombre"], r["sal"], r["hash"]) for r in registros}


def autenticar(usuario, clave):
    u = cargar_usuarios().get(str(usuario).strip().lower())
    return u if u and u.verificar(str(clave)) else None


def _cli(args):
    if len(args) != 4 or args[0] != "agregar" or args[2] not in CLASES:
        print(__doc__)
        return
    _, usuario, rol, nombre = args
    clave = getpass.getpass(f"Contraseña para {usuario}: ")
    if len(clave) < 6:
        print("La contraseña debe tener al menos 6 caracteres.")
        return
    usuarios = cargar_usuarios()
    usuarios[usuario.lower()] = crear(usuario.lower(), clave, rol, nombre)
    _guardar(usuarios)
    print(f"Usuario {usuario} guardado con rol {rol}.")


if __name__ == "__main__":
    _cli(sys.argv[1:])
