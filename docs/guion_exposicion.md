# Guion de la exposición final

Duración objetivo: **15 minutos** (10 de diapositivas + 5 de demo) y luego preguntas.
Las notas de cada diapositiva en la PPT tienen el texto sugerido. El reparto es una propuesta; ajústenlo entre ustedes.

## Reparto

| Diapositivas | Quién | Tema | Tiempo |
| --- | --- | --- | --- |
| 1-4 | Camila | Portada, problemática, solución, objetivos | 3 min |
| 5-7 | Michael | Tecnologías, arquitectura, flujo | 2.5 min |
| 8-11 | Axel | Scala y Prolog (módulo y código) | 3 min |
| 12-14 | Eidan | Python, integración, pruebas | 2 min |
| 15 | Eidan (maneja) + todos | Demostración en vivo | 5 min |
| 16 | Eidan | Conclusiones y preguntas | 1 min |

## Antes de empezar (10 minutos antes)

1. Abrir una terminal en la carpeta del repo y correr `py main.py` una vez (calienta Scala para que la demo sea rápida).
2. Revisar que `data/candidatos.json` y `data/puestos.json` tengan solo los datos originales (6 candidatos, 2 puestos).
3. Correr `py web.py` y dejar el navegador en la pantalla de login, con zoom al 110 % para que se vea en el proyector.
4. Tener la PPT abierta en la diapositiva 1 y la terminal lista en otra ventana.

## Demo en vivo (diapositiva 15)

| Paso | Qué hacer | Qué decir |
| --- | --- | --- |
| 1 | Entrar con `admin` / `admin123` | "La contraseña está cifrada con PBKDF2; el servidor maneja la sesión." |
| 2 | Pestaña **Evaluación**, puesto p1 | "Scala dio el puntaje, Prolog la inferencia; las 6 filas coinciden." |
| 3 | Clic en **¿Por qué?** de Luis | "Esto lo responde la regla `motivo/3` de Prolog: experiencia, estudios, nota y sql." |
| 4 | **Puestos** → registrar *Ingeniero de IA*, 2 años, bachiller, nota 75, `python, prolog` | "No escribimos ninguna regla nueva: Python genera los hechos y Prolog los razona." |
| 5 | Volver a **Evaluación** (queda en p3) | "Carla sale apta con 94; a los demás Prolog les dice qué les falta." |
| 6 | **Estadísticas** → **Descargar Excel** y abrirlo | "Esto es pandas y numpy: promedio, desviación, matriz y mejor puesto por candidato." |
| 7 | **Salir** → entrar con `evaluador` / `eval123`, botón ☾ | "El evaluador solo consulta; si intenta registrar algo, el servidor responde 403." |
| 8 | (Opcional) terminal: `py -m unittest discover -s pruebas -v` | "21 pruebas automáticas, incluida la integración real con Scala y Prolog." |
| 9 | Entrar otra vez como admin y **eliminar** el puesto p3 | Deja los datos como estaban. |

## Plan B (si algo falla)

- **La web no abre:** mostrar `py main.py` en la terminal, que tiene las mismas tablas, motivos y estadísticas.
- **Scala tarda mucho:** explicar que la primera ejecución compila; seguir con la diapositiva 14 mientras carga.
- **Sin proyector para la demo:** usar las capturas de la diapositiva 15 y del informe (figuras 4 a 9).

## Preguntas probables

| Pregunta | Respuesta corta |
| --- | --- |
| ¿Por qué tres lenguajes y no uno? | Cada paradigma resuelve mejor una parte: Scala procesa, Prolog razona y explica, Python integra y analiza. |
| ¿Cómo se comunican? | Por procesos: stdin/stdout con Scala, archivo de hechos y `swipl -g` con Prolog. |
| ¿Qué pasa si Scala y Prolog no coinciden? | La columna Coincide lo marcaría; las pruebas verifican que coincidan en todos los casos. |
| ¿Dónde está la herencia? | `Administrador(Usuario)` en `integracion/usuarios.py`. |
| ¿Dónde usan pandas y numpy? | `integracion/estadisticas.py`: DataFrame, groupby, pivot_table, media, mediana y desviación. |
| ¿Dónde está el Map de Scala? | `Funciones.resumen` con `groupBy`; opción 7 del menú. |
| ¿Es seguro el login? | Hash con sal (PBKDF2-SHA256), cookie HttpOnly y control de rol en el servidor. |
