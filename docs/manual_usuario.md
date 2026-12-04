# Manual de usuario

## 1. Instalación

Requisitos: JDK 17+, [Scala CLI](https://scala-cli.virtuslab.org/install), [SWI-Prolog](https://www.swi-prolog.org/download/stable) (marcar "Add swipl to the system PATH") y Python 3.10+ (marcar "Add python.exe to PATH").

Desde la carpeta del proyecto:

```powershell
py -m pip install -r requirements.txt
```

Instala `pandas`, `numpy` y `openpyxl` (estadísticas y exportación a Excel).

## 2. Modo consola

```powershell
py main.py
```

Muestra, por cada puesto, el puntaje y la clasificación de Scala, la inferencia de Prolog, si coinciden y el motivo cuando un candidato no cumple. Al final imprime las estadísticas y guarda `data/resultados.json`.

## 3. Interfaz web

```powershell
py web.py
```

Se abre `http://localhost:8000`. Para detener el servidor: `Ctrl+C`.

### Iniciar sesión

| Usuario | Contraseña | Puede |
| --- | --- | --- |
| `admin` | `admin123` | Ver todo, registrar y eliminar candidatos y puestos |
| `evaluador` | `eval123` | Solo consultar evaluaciones y estadísticas |

Para crear otro usuario o cambiar una contraseña:

```powershell
py -m integracion.usuarios agregar maria admin "María López"
```

### Pestañas

- **Evaluación**: elige un puesto. Verás las métricas, los requisitos y el ranking con la clasificación de Scala y de Prolog. El botón **¿Por qué?** muestra qué requisitos no cumple el candidato (módulo de explicación de Prolog).
- **Estadísticas**: promedio, mediana, desviación, matriz candidato × puesto y el mejor puesto de cada candidato. Botones **Descargar Excel** y **Descargar CSV**.
- **Candidatos**: lista, formulario para registrar y botón para eliminar (solo admin).
- **Puestos**: lista, formulario para registrar un puesto nuevo con sus requisitos y botón para eliminar (solo admin). Las reglas de Prolog se aplican solas al nuevo puesto.

El botón ☾ / ☀ cambia entre modo claro y oscuro.

## 4. Menú de Scala

```powershell
scala-cli run scala/
```

Opciones: listar, registrar y buscar candidatos, evaluar con Scala, consultar a Prolog y resumen por puesto (`Map`).

## 5. Solo Prolog

```powershell
swipl prolog/conocimiento.pl
```

```prolog
?- findall(C, recomendado(C, p1), L).
?- motivo(c2, p1, M).
```

Salir con `halt.`

## 6. Pruebas automáticas

```powershell
py -m unittest discover -s pruebas -v
```

## 7. Problemas frecuentes

| Mensaje | Solución |
| --- | --- |
| `No se encontró scala-cli en el PATH` | Instalar Scala CLI y abrir una terminal nueva |
| `No se encontró swipl` | Reinstalar SWI-Prolog marcando "Add to PATH" |
| `Falta una librería (pandas, numpy u openpyxl)` | `py -m pip install -r requirements.txt` |
| La página se ve antigua | Recargar con `Ctrl+F5` |
| Se agregaron datos de prueba | Eliminarlos desde la web con el usuario admin |
