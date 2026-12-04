# Pruebas de Scala

Ejecutar: `scala-cli run scala/` (menú) o `py main.py` (integrado).

Puntaje = experiencia + estudios + habilidades + nota (25 puntos cada uno, proporcional y con tope).

## Puesto p1 · Desarrollador Backend (3 años, licenciado, nota 75, scala + sql)

| Candidato | Exp. | Estudios | Nota | Habilidades | Puntaje esperado | Clasificación esperada |
| --- | --- | --- | --- | --- | --- | --- |
| Ana | 5 | licenciado | 90 | scala, prolog, sql | 97 | Apto |
| Marta | 4 | licenciado | 85 | python, sql, scala | 96 | Apto |
| Diego | 3 | licenciado | 80 | scala, sql | 95 | Apto |
| Carla | 6 | maestría | 78 | scala, prolog, python | 81 | EnEvaluacion |
| Luis | 2 | técnico | 70 | scala, git | 53 | NoApto |
| Jose | 1 | bachiller | 60 | html | 39 | NoApto |

## Puesto p2 · Analista de Datos (2 años, bachiller, nota 70, python + sql)

| Candidato | Puntaje esperado | Clasificación esperada |
| --- | --- | --- |
| Marta | 96 | Apto |
| Ana | 84 | EnEvaluacion |
| Diego | 82 | EnEvaluacion |
| Carla | 81 | EnEvaluacion |
| Luis | 54 | NoApto |
| Jose | 52 | NoApto |

## Menú

| Opción | Prueba | Resultado esperado |
| --- | --- | --- |
| 1 | Listar candidatos | 6 candidatos (c1 a c6) leídos de `data/candidatos.json` |
| 3 | Registrar con id repetido `c1` | `Error: Ya existe un candidato con id c1` (Either) |
| 3 | Registrar con nota `abc` | `Datos inválidos, no se registró.` (Option) |
| 7 | Resumen por puesto (Map) | Backend `Apto: 3 \| EnEvaluacion: 1 \| NoApto: 2`; Analista `Apto: 1 \| EnEvaluacion: 3 \| NoApto: 2` |
