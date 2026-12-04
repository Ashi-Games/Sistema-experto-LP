# Sistema Experto de Selección de Candidatos

Proyecto final del curso **Lenguajes de Programación** (UTP). Sistema experto multilenguaje que evalúa candidatos para puestos de trabajo según experiencia, estudios, habilidades y nota de entrevista.

- **Python**: integrador. Lee los datos, se comunica con Scala y Prolog, calcula estadísticas (pandas, numpy) y ofrece una interfaz web con login.
- **Scala**: lógica principal (puntaje, clasificación con pattern matching, ranking, `Map`, `filter`).
- **Prolog**: base de conocimientos, reglas de inferencia y módulo de explicación (`motivo/3`).

## Arquitectura

```
                 USUARIO
                    |
        Python (main.py / web.py)
           /                \
       Scala               Prolog
   (puntaje y           (reglas, inferencia
  clasificación)          y explicación)
           \                /
              RESULTADO
```

Flujo: Python lee `data/*.json` → Scala calcula puntajes → Python genera `prolog/hechos.pl` → Prolog infiere y explica → Python compara, calcula estadísticas y muestra el resultado.

Detalle en [`docs/arquitectura.md`](docs/arquitectura.md).

## Requisitos

| Herramienta | Versión probada | Verificar con |
| --- | --- | --- |
| JDK | 17 o superior (probado con 24) | `java -version` |
| [Scala CLI](https://scala-cli.virtuslab.org/install) | reciente | `scala-cli version` |
| [SWI-Prolog](https://www.swi-prolog.org/download/stable) | 10.1.7 | `swipl --version` |
| Python | 3.10 o superior (probado con 3.14) | `py --version` |

Al instalar SWI-Prolog marca **"Add swipl to the system PATH"**; al instalar Python, **"Add python.exe to PATH"**. Luego:

```bash
py -m pip install -r requirements.txt
```

## Cómo ejecutar

Siempre desde la carpeta raíz del repo.

### Interfaz web

```bash
py web.py
```

Se abre `http://localhost:8000` (Ctrl+C para detener).

| Usuario | Contraseña | Rol |
| --- | --- | --- |
| `admin` | `admin123` | Registra y elimina candidatos y puestos |
| `evaluador` | `eval123` | Solo consulta |

Pestañas: **Evaluación** (ranking Scala vs Prolog y "¿Por qué?"), **Estadísticas** (pandas/numpy, descarga Excel/CSV), **Candidatos** y **Puestos**. Incluye modo oscuro.

Para agregar usuarios: `py -m integracion.usuarios agregar <usuario> <admin|evaluador> "<Nombre>"`.

### Consola

```bash
py main.py
```

### Menú de Scala

```bash
scala-cli run scala/
```

Lee los mismos `data/*.json`. La opción 6 consulta a Prolog y la 7 muestra un resumen por puesto con un `Map`.

### Solo Prolog

```bash
swipl prolog/conocimiento.pl
```

```prolog
?- findall(C, recomendado(C, p1), L).
?- findall(M, motivo(c2, p1, M), L).
```

### Pruebas

```bash
py -m unittest discover -s pruebas -v
```

Casos esperados en `pruebas/prueba_scala.md`, `prueba_prolog.md` y `prueba_integracion.md`. Manual completo en [`docs/manual_usuario.md`](docs/manual_usuario.md).

## Estructura

```
.
├── main.py                    # integrador en consola
├── web.py                     # servidor web, login y API REST
├── requirements.txt           # pandas, numpy, openpyxl
├── data/
│   ├── candidatos.json
│   ├── puestos.json
│   ├── usuarios.json          # contraseñas cifradas (PBKDF2)
│   └── resultados.json        # generado
├── integracion/
│   ├── datos.py               # lectura y guardado de JSON
│   ├── scala_service.py       # Python -> Scala (subprocess)
│   ├── generador.py           # genera prolog/hechos.pl
│   ├── prolog_service.py      # Python -> Prolog (subprocess)
│   ├── comparar.py            # junta Scala + Prolog y explica
│   ├── estadisticas.py        # pandas + numpy, exportación
│   └── usuarios.py            # clases Usuario / Administrador
├── scala/                     # Modelos, Funciones, Repositorio, Datos, Integracion, Prolog, Menu, Main
├── prolog/
│   ├── conocimiento.pl        # reglas y módulo de explicación
│   └── hechos.pl              # generado por Python
├── web/                       # index.html, login.html, app.js, login.js, tema.js, estilos.css
├── docs/                      # arquitectura.md, manual_usuario.md
├── pruebas/                   # test_sistema.py y casos de prueba
└── Entregrables/              # informe y presentación
```

## Integrantes

Curso Lenguajes de Programación — UTP, 8.º ciclo. Docente: José Antonio Espinal Teves.

- Berrocal Reyes, Camila
- Cisneros Ilizarbe, Michael
- Huamani Aguirre, Axel
- Limaylla Santos, Eidan

Licencia MIT.
