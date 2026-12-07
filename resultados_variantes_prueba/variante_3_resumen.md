# Resumen del caso G3

- Tiempo de ejecución: `0.000428` segundos
- Estados DP registrados: `210`

| Sección | Seleccionados | Costo | Reducción | Duración | Factible | Pérdida de reducción vs. voraz |
|---|---|---:|---:|---:|:---:|---:|
| Aceleracion | E02, E03, E04, E05, E07 | 20 | 28 | 99 | True | N/A |
| Auditoria voraz | E10_completa | 1 | N/A | N/A | True | N/A |
| Auditoria ponderada | E01_completa | 1 | N/A | N/A | True | N/A |
| Presupuesto conjunto | Auditoria: E01_completa \| Aceleracion: E02, E03, E05, E07, E08 | 20 | 27 | 100 | True | 0 |

La tabla resume el resultado; la traza completa de cada estado DP está en el archivo JSON original.
