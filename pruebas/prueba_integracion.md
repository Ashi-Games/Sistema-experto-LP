# Pruebas de integración (Python + Scala + Prolog)

Automáticas: `py -m unittest discover -s pruebas -v` (21 pruebas; las 3 de integración real se saltan si falta `scala-cli` o `swipl`).

## Casos manuales

| # | Prueba | Pasos | Resultado esperado |
| --- | --- | --- | --- |
| 1 | Consola completa | `py main.py` | 12 evaluaciones, columna OK en `si` las 12 veces, estadísticas con coincidencia 100 % y `data/resultados.json` creado |
| 2 | Login incorrecto | Web → usuario `admin`, clave `x` | "Usuario o contraseña incorrectos" |
| 3 | Rol evaluador | Entrar como `evaluador` | No aparecen formularios ni botones Eliminar; la API responde 403 si se intenta registrar |
| 4 | Registrar candidato | Admin → Candidatos → Rosa, 3 años, licenciado, nota 88, `scala, sql` | Aparece en Evaluación de Backend como Apto/Recomendado |
| 5 | Registrar puesto | Admin → Puestos → Ingeniero de IA, 2 años, bachiller, nota 75, `python, prolog` | Carla 94 Apto; el resto con su motivo en "¿Por qué?" |
| 6 | Explicación | Evaluación → p1 → "¿Por qué?" en Luis | Experiencia 2 (pide 3), estudios técnico (pide licenciado), nota 70 (pide 75), falta sql |
| 7 | Exportar | Estadísticas → Descargar Excel / CSV | Archivo con hojas "Evaluaciones" y "Por puesto" |
| 8 | Validaciones | Registrar puesto con nombre repetido o nota 150 | Mensaje de error, no se guarda |
| 9 | Sesión | Pulsar "Salir" y volver a `http://localhost:8000` | Redirige al login |

## Resultado de referencia (datos originales)

| Puesto | Coincidencia Scala/Prolog | Promedio | Mejor |
| --- | --- | --- | --- |
| Desarrollador Backend | 6/6 | 76.8 | Ana (97) |
| Analista de Datos | 6/6 | 74.8 | Marta (96) |
