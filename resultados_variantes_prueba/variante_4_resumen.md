# Resumen del caso G3

- Tiempo de ejecución: `0.000705` segundos
- Estados DP registrados: `250`

| Sección | Seleccionados | Costo | Reducción | Duración | Factible | Pérdida de reducción vs. voraz |
|---|---|---:|---:|---:|:---:|---:|
| Aceleracion | E01, E03, E04, E07, E09, E10 | 24 | 34 | 77 | True | N/A |
| Auditoria voraz | E10_completa | 1 | N/A | N/A | True | N/A |
| Auditoria ponderada | E01_completa | 1 | N/A | N/A | True | N/A |
| Presupuesto conjunto | Auditoria: E01_completa \| Aceleracion: E02, E03, E07, E09, E10 | 24 | 33 | 78 | True | 0 |

La tabla resume el resultado; la traza completa de cada estado DP está en el archivo JSON original.
