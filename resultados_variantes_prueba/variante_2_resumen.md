# Resumen del caso G3

- Tiempo de ejecución: `0.000817` segundos
- Estados DP registrados: `310`

| Sección | Seleccionados | Costo | Reducción | Duración | Factible | Pérdida de reducción vs. voraz |
|---|---|---:|---:|---:|:---:|---:|
| Aceleracion | E01, E02, E03, E04, E05, E06, E09 | 30 | 40 | 80 | True | N/A |
| Auditoria voraz | E03_completa, E10_completa | 12 | N/A | N/A | True | N/A |
| Auditoria ponderada | E03_completa, E01_completa, E02_completa | 10 | N/A | N/A | True | N/A |
| Presupuesto conjunto | Auditoria: E01_completa, E02_completa \| Aceleracion: E01, E02, E03, E04, E05, E06 | 30 | 31 | 89 | True | 4 |

La tabla resume el resultado; la traza completa de cada estado DP está en el archivo JSON original.
