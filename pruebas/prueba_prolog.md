# Pruebas de Prolog

Ejecutar: `swipl prolog/conocimiento.pl` (los hechos los genera `py main.py`).

## Inferencia

| Consulta | Resultado esperado |
| --- | --- |
| `findall(C, recomendado(C, p1), L).` | `L = [c1, c3]` (Ana, Marta) |
| `findall(C, apto(C, p1), L).` | `L = [c1, c3, c6]` |
| `findall(C, en_evaluacion(C, p1), L).` | `L = [c5]` (Carla) |
| `findall(C, no_apto(C, p1), L).` | `L = [c2, c4]` (Luis, Jose) |
| `findall(C, recomendado(C, p2), L).` | `L = [c3]` (Marta) |
| `findall(C, en_evaluacion(C, p2), L).` | `L = [c1, c5, c6]` |

## Módulo de explicación (`motivo/3`)

| Consulta | Resultado esperado |
| --- | --- |
| `motivo(c1, p1, M).` | `false` (Ana cumple todo) |
| `findall(M, motivo(c5, p1, M), L).` | `L = [falta_habilidad(sql)]` |
| `findall(M, motivo(c2, p1, M), L).` | `L = [experiencia(2,3), estudios(tecnico,licenciado), nota(70,75), falta_habilidad(sql)]` |
| `findall(M, motivo(c4, p2, M), L).` | `L = [experiencia(1,2), nota(60,70), falta_habilidad(python), falta_habilidad(sql)]` |

Propiedad que verifica `pruebas/test_sistema.py`: un candidato es **apto si y solo si no tiene ningún motivo**.
