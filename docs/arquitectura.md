# Arquitectura del sistema

## Vista general

```
                    USUARIO
          (consola: main.py · navegador: web.py)
                       │
                       ▼
              ┌─────────────────┐
              │     PYTHON      │  integración, datos, web, estadísticas
              └────────┬────────┘
             ┌─────────┴─────────┐
             ▼                   ▼
      ┌────────────┐      ┌────────────┐
      │   SCALA    │      │   PROLOG   │
      │ puntaje y  │      │ reglas e   │
      │ clasific.  │      │ inferencia │
      └─────┬──────┘      └─────┬──────┘
            └─────────┬─────────┘
                      ▼
                  RESULTADO
     (tabla comparada, explicación, estadísticas)
```

## Responsabilidades

| Tecnología | Responsabilidad | Archivos |
| --- | --- | --- |
| Scala | Lógica principal: puntaje 0-100, clasificación con pattern matching, ranking, menú de consola | `scala/*.scala` |
| Prolog | Base de conocimientos: hechos, reglas `apto`, `recomendado`, `en_evaluacion`, `no_apto` y módulo de explicación `motivo/3` | `prolog/conocimiento.pl`, `prolog/hechos.pl` |
| Python | Integración: lee los JSON, llama a Scala y Prolog, compara, calcula estadísticas (pandas/numpy), sirve la web con login | `main.py`, `web.py`, `integracion/*.py` |

## Flujo (semana 17)

```
Python obtiene datos (data/candidatos.json, data/puestos.json)
   ↓
Scala procesa (stdin → puntaje y clasificación → stdout)
   ↓
Python genera prolog/hechos.pl con los mismos datos
   ↓
Prolog realiza inferencias (recomendado / en_evaluacion / no_apto / motivo)
   ↓
Python compara Scala vs Prolog, calcula estadísticas y muestra el resultado
```

## Comunicación entre lenguajes

### Python → Scala (`integracion/scala_service.py`)

Se ejecuta `scala-cli run scala/ -- --stdin` con `subprocess` y se envía por la entrada estándar:

```
P|p1|Desarrollador Backend|3|licenciado|75|scala,sql
C|c1|Ana|5|licenciado|90|scala,prolog,sql
```

Scala responde por la salida estándar una línea por evaluación:

```
R|p1|c1|97|Apto
```

### Python → Prolog (`integracion/prolog_service.py`)

1. `integracion/generador.py` escribe `prolog/hechos.pl` (`candidato/5`, `habilidad/2`, `puesto/5`, `requiere/2`).
2. Se ejecuta `swipl -q -s prolog/conocimiento.pl -g <meta> -t halt`.
3. Prolog imprime `relacion|puesto|candidato` y `motivo|puesto|candidato|termino`, por ejemplo `motivo|p1|c2|experiencia(2,3)`.

## Modelo de datos

| Entidad | Campos |
| --- | --- |
| Candidato | `id`, `nombre`, `anios_exp`, `estudios` (tecnico, bachiller, licenciado, maestria), `nota` (0-100), `habilidades` |
| Puesto | `id`, `nombre`, `exp_min`, `estudios_min`, `nota_min`, `requisitos` |
| Usuario | `usuario`, `nombre`, `rol` (admin, evaluador), `sal`, `hash` (PBKDF2-SHA256) |
| Resultado | `puesto`, `candidato`, `puntaje`, `scala`, `prolog`, `ok`, `motivos` |

## Puntaje (Scala)

Cuatro partes de 25 puntos, cada una proporcional a lo que exige el puesto y con tope de 25:
experiencia, estudios, habilidades requeridas y nota de entrevista.

| Clasificación | Condición |
| --- | --- |
| Apto | Cumple experiencia, estudios, nota y todas las habilidades |
| EnEvaluacion | Cumple experiencia y estudios, pero no todo lo demás |
| NoApto | No cumple experiencia o estudios |

Prolog además marca **Recomendado** a los aptos con nota ≥ 85.

## API web (`web.py`)

| Método | Ruta | Rol | Descripción |
| --- | --- | --- | --- |
| POST | `/api/login`, `/api/logout` | público | Inicia o cierra sesión (cookie HttpOnly, 8 h) |
| GET | `/api/sesion` | cualquiera | Usuario actual |
| GET | `/api/datos` | cualquiera | Candidatos y puestos |
| GET | `/api/evaluar` | cualquiera | Scala + Prolog comparados, con motivos |
| GET | `/api/estadisticas` | cualquiera | Resumen con pandas y numpy |
| GET | `/api/exportar?formato=csv\|xlsx` | cualquiera | Descarga de resultados |
| POST / DELETE | `/api/candidatos`, `/api/puestos` | admin | Registrar o eliminar |
