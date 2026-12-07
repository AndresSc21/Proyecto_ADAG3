# Resumen del caso G3

- Tiempo de ejecución: `0.013909` segundos
- Estados DP registrados: `1460`

| Sección | Seleccionados | Costo | Reducción | Duración | Factible | Pérdida de reducción vs. voraz |
|---|---|---:|---:|---:|:---:|---:|
| Aceleracion | E02, E03, E04, E06, E08, E12 | 72 | 55 | 446 | True | N/A |
| Auditoria voraz | E18_completa, E19_completa, E20_completa, E01_parcial | 24 | N/A | N/A | True | N/A |
| Auditoria ponderada | E01_parcial, E12_completa, E13_completa, E18_parcial, E11_completa | 25 | N/A | N/A | True | N/A |
| Presupuesto conjunto | Auditoria: E07_completa, E17_completa, E18_completa, E19_parcial \| Aceleracion: E03, E04, E06, E08, E12, E16 | 100 | 58 | 443 | True | 1 |

La tabla resume el resultado; la traza completa de cada estado DP está en el archivo JSON original.
