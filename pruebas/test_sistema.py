"""Pruebas automáticas del sistema experto.

Ejecutar desde la raíz del repo:
    py -m unittest discover -s pruebas -v

Las pruebas de integración (Scala y Prolog reales) se saltan solas si
scala-cli o swipl no están instalados.
"""
import json
import shutil
import sys
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import web  # noqa: E402
from integracion import estadisticas, usuarios  # noqa: E402
from integracion.comparar import coinciden, combinar, explicar, veredicto_prolog  # noqa: E402
from integracion.datos import cargar_candidatos, cargar_puestos  # noqa: E402

CANDIDATOS = [
    {"id": "c1", "nombre": "Ana", "anios_exp": 5, "estudios": "licenciado", "nota": 90, "habilidades": ["scala", "sql"]},
    {"id": "c2", "nombre": "Luis", "anios_exp": 2, "estudios": "tecnico", "nota": 70, "habilidades": ["scala"]},
]
PUESTOS = [{"id": "p1", "nombre": "Backend", "exp_min": 3, "estudios_min": "licenciado", "nota_min": 75, "requisitos": ["scala", "sql"]}]
RESULTADOS_SCALA = [
    {"puesto": "p1", "candidato": "c1", "puntaje": 97, "clasificacion": "Apto"},
    {"puesto": "p1", "candidato": "c2", "puntaje": 53, "clasificacion": "NoApto"},
]
INFERENCIA = {"p1": {"recomendado": ["c1"], "en_evaluacion": [], "no_apto": ["c2"],
                     "motivos": {"c2": ["experiencia(2,3)", "falta_habilidad(sql)"]}}}


class TestComparacion(unittest.TestCase):
    def test_recomendado_equivale_a_apto(self):
        self.assertTrue(coinciden("Apto", "Recomendado"))
        self.assertTrue(coinciden("NoApto", "NoApto"))
        self.assertFalse(coinciden("Apto", "NoApto"))

    def test_veredicto_prolog(self):
        self.assertEqual(veredicto_prolog(INFERENCIA["p1"], "c1"), "Recomendado")
        self.assertEqual(veredicto_prolog(INFERENCIA["p1"], "c2"), "NoApto")

    def test_combinar_ordena_y_explica(self):
        filas = combinar(CANDIDATOS, PUESTOS, RESULTADOS_SCALA, INFERENCIA)[0]["filas"]
        self.assertEqual([f["nombre"] for f in filas], ["Ana", "Luis"])
        self.assertTrue(all(f["ok"] for f in filas))
        self.assertEqual(filas[0]["motivos"], [])
        self.assertIn("Falta la habilidad: sql", filas[1]["motivos"])


class TestExplicacion(unittest.TestCase):
    def test_textos(self):
        self.assertEqual(explicar("experiencia(2,3)"), "Experiencia: 2 años (pide 3 años)")
        self.assertEqual(explicar("estudios(tecnico,licenciado)"), "Estudios: técnico (pide licenciado)")
        self.assertEqual(explicar("nota(70,75)"), "Nota de entrevista: 70 (pide 75)")
        self.assertEqual(explicar("falta_habilidad(machine learning)"), "Falta la habilidad: machine learning")


class TestValidacion(unittest.TestCase):
    def test_candidato_valido(self):
        c = web.validar_candidato({"nombre": " Rosa ", "anios_exp": "3", "estudios": "Licenciado",
                                   "nota": 88, "habilidades": "Scala, SQL, scala"}, CANDIDATOS)
        self.assertEqual(c["id"], "c3")
        self.assertEqual(c["nombre"], "Rosa")
        self.assertEqual(c["habilidades"], ["scala", "sql"])     # minúsculas y sin repetidos

    def test_candidato_invalido(self):
        base = {"nombre": "X", "anios_exp": 1, "estudios": "licenciado", "nota": 50, "habilidades": "a"}
        for campo, valor in [("nota", 150), ("anios_exp", "abc"), ("estudios", "doctor"),
                             ("nombre", ""), ("nombre", "a|b"), ("habilidades", "")]:
            with self.subTest(campo=campo, valor=valor), self.assertRaises(ValueError):
                web.validar_candidato({**base, campo: valor}, CANDIDATOS)

    def test_puesto_repetido(self):
        with self.assertRaises(ValueError):
            web.validar_puesto({"nombre": "backend", "exp_min": 1, "estudios_min": "bachiller",
                                "nota_min": 60, "requisitos": "x"}, PUESTOS)

    def test_puesto_valido(self):
        p = web.validar_puesto({"nombre": "IA", "exp_min": 2, "estudios_min": "bachiller",
                                "nota_min": 70, "requisitos": "python, prolog"}, PUESTOS)
        self.assertEqual((p["id"], p["requisitos"]), ("p2", ["python", "prolog"]))


class TestUsuarios(unittest.TestCase):
    def test_contrasena_cifrada(self):
        u = usuarios.crear("ana", "secreta1", "admin", "Ana")
        self.assertNotIn("secreta1", json.dumps(u.a_dict()))
        self.assertTrue(u.verificar("secreta1"))
        self.assertFalse(u.verificar("otra"))

    def test_herencia_y_roles(self):
        admin = usuarios.crear("a", "x" * 6, "admin", "A")
        evaluador = usuarios.crear("e", "x" * 6, "evaluador", "E")
        self.assertIsInstance(admin, usuarios.Administrador)
        self.assertIsInstance(admin, usuarios.Usuario)            # herencia
        self.assertTrue(admin.puede_editar)
        self.assertFalse(evaluador.puede_editar)


class TestEstadisticas(unittest.TestCase):
    def setUp(self):
        self.eval = combinar(CANDIDATOS, PUESTOS, RESULTADOS_SCALA, INFERENCIA)

    def test_resumen(self):
        r = estadisticas.resumen(self.eval)
        self.assertEqual(r["general"]["evaluaciones"], 2)
        self.assertEqual(r["general"]["promedio"], 75.0)
        self.assertEqual(r["general"]["coincidencia"], 100.0)
        self.assertEqual(r["puestos"][0]["mejor"], "Ana")
        self.assertEqual(r["puestos"][0]["desviacion"], 22.0)

    def test_exportar_csv(self):
        datos, tipo, nombre = estadisticas.exportar(self.eval, "csv")
        texto = datos.decode("utf-8-sig")
        self.assertTrue(nombre.endswith(".csv"))
        self.assertIn("Candidato", texto.splitlines()[0])
        self.assertIn("Cumple todos los requisitos", texto)

    def test_exportar_excel(self):
        try:
            import openpyxl  # noqa: F401
        except ImportError:
            self.skipTest("openpyxl no instalado")
        datos, _, nombre = estadisticas.exportar(self.eval, "xlsx")
        self.assertTrue(nombre.endswith(".xlsx"))
        self.assertEqual(datos[:2], b"PK")                       # un .xlsx es un zip

    def test_formato_invalido(self):
        with self.assertRaises(ValueError):
            estadisticas.exportar(self.eval, "pdf")


class TestSeguridadWeb(unittest.TestCase):
    """Levanta el servidor en otro puerto con usuarios de prueba (no toca data/)."""

    @classmethod
    def setUpClass(cls):
        cls.usuarios = {u.usuario: u for u in (usuarios.crear("admin", "admin123", "admin", "Admin"),
                                               usuarios.crear("eva", "eval123", "evaluador", "Eva"))}
        cls._orig = (web.cargar_usuarios, web.autenticar)
        web.cargar_usuarios = lambda: cls.usuarios
        web.autenticar = lambda u, c: cls.usuarios.get(u) if cls.usuarios.get(u) and cls.usuarios[u].verificar(c) else None
        cls.servidor = web.ThreadingHTTPServer(("127.0.0.1", 0), web.Manejador)
        cls.servidor.RequestHandlerClass.log_message = lambda *a: None
        cls.url = f"http://127.0.0.1:{cls.servidor.server_port}"
        threading.Thread(target=cls.servidor.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        web.cargar_usuarios, web.autenticar = cls._orig

    def pedir(self, metodo, ruta, cuerpo=None, cookie=None):
        req = urllib.request.Request(self.url + ruta, method=metodo,
                                     data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
                                     headers={"Content-Type": "application/json", **({"Cookie": cookie} if cookie else {})})
        opener = urllib.request.build_opener(_SinRedireccion)
        try:
            with opener.open(req) as r:
                return r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read()

    def login(self, usuario, clave):
        codigo, cab, _ = self.pedir("POST", "/api/login", {"usuario": usuario, "clave": clave})
        self.assertEqual(codigo, 200)
        return cab["Set-Cookie"].split(";")[0]

    def test_sin_sesion(self):
        self.assertEqual(self.pedir("GET", "/api/datos")[0], 401)
        codigo, cab, _ = self.pedir("GET", "/")
        self.assertEqual((codigo, cab["Location"]), (302, "/login.html"))
        self.assertEqual(self.pedir("GET", "/login.html")[0], 200)

    def test_clave_incorrecta(self):
        self.assertEqual(self.pedir("POST", "/api/login", {"usuario": "admin", "clave": "mal"})[0], 401)

    def test_evaluador_no_puede_editar(self):
        cookie = self.login("eva", "eval123")
        self.assertEqual(self.pedir("GET", "/api/sesion", cookie=cookie)[0], 200)
        self.assertEqual(self.pedir("POST", "/api/candidatos", {"nombre": "X"}, cookie=cookie)[0], 403)
        self.assertEqual(self.pedir("DELETE", "/api/puestos/p1", cookie=cookie)[0], 403)

    def test_admin_y_logout(self):
        cookie = self.login("admin", "admin123")
        codigo, _, cuerpo = self.pedir("GET", "/api/sesion", cookie=cookie)
        self.assertTrue(json.loads(cuerpo)["puede_editar"])
        self.pedir("POST", "/api/logout", cookie=cookie)
        self.assertEqual(self.pedir("GET", "/api/sesion", cookie=cookie)[0], 401)


class _SinRedireccion(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


@unittest.skipUnless(shutil.which("scala-cli") and (shutil.which("swipl") or Path(r"C:\Program Files\swipl\bin\swipl.exe").exists()),
                     "scala-cli o swipl no instalados")
class TestIntegracionReal(unittest.TestCase):
    """Scala y Prolog reales con los datos de data/*.json."""

    @classmethod
    def setUpClass(cls):
        from integracion.comparar import evaluar_todo
        cls.eval = evaluar_todo(cargar_candidatos(), cargar_puestos())

    def test_scala_y_prolog_coinciden(self):
        filas = [f for b in self.eval for f in b["filas"]]
        self.assertEqual(len(filas), len(cargar_candidatos()) * len(cargar_puestos()))
        self.assertTrue(all(f["ok"] for f in filas))

    def test_apto_si_y_solo_si_no_hay_motivos(self):
        for b in self.eval:
            for f in b["filas"]:
                with self.subTest(puesto=b["puesto"]["id"], candidato=f["nombre"]):
                    self.assertEqual(f["scala"] == "Apto", f["motivos"] == [])

    def test_caso_conocido(self):
        p1 = next(b for b in self.eval if b["puesto"]["id"] == "p1")
        ana = next((f for f in p1["filas"] if f["id"] == "c1"), None)
        if ana is None:
            self.skipTest("Datos de prueba modificados")
        self.assertEqual((ana["puntaje"], ana["prolog"]), (97, "Recomendado"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
