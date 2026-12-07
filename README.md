# Proyecto_ADAG3 — Ruta

Segunda entrega de **Análisis y Diseño de Algoritmos 2026-B**.

Equipo G3:

- Andres Felipe Salazar
- Manuel Alejandro Hurtado

## Alcance

La solución implementa:

1. Aceleración óptima de una cadena de etapas mediante Mochila 0/1 y programación dinámica.
2. Cobertura de auditoría mediante el algoritmo voraz de Set Cover.
3. Variante de auditoría ponderada por costo.
4. Optimización conjunta de auditoría y aceleración bajo un presupuesto único.
5. Flujo DAG: ruta crítica, solución exacta por enumeración y heurística.
6. Comparación del voraz contra el óptimo en instancias pequeñas.
7. Trazas reproducibles de decisiones, costos, reducciones y cobertura.
8. Generación de instancias sintéticas y medición de tiempos.

Los datos privados de la profesora no forman parte del repositorio. El
adaptador acepta el mismo formato de caso y puede ejecutarlos sin modificar la
lógica del algoritmo.

## Requisitos

- Python 3.10 o superior.
- La solución y las pruebas no requieren dependencias externas.
- Para generar las gráficas de los experimentos se requiere `matplotlib`:

```powershell
python -m pip install -r requirements.txt
```

## Ejecución

Desde la raíz del repositorio:

```powershell
python -m unittest discover -s tests -v
python scripts/run_demo.py
python scripts/benchmark.py --output resultados/benchmark.csv
```

Para ejecutar un caso JSON:

```powershell
python scripts/run_case.py data/casos_profesora/caso_01.json |
  Set-Content -Encoding utf8 resultados/caso_01.json
```

Para ejecutar una de las reglas individuales de la heurística DAG:

```powershell
python scripts/run_case.py data/casos_profesora/caso_01.json --dag-rule 1
```

`--dag-rule` acepta `1`, `2` o `3`; si se omite, se conserva la heurística base.

La salida incluye el resultado y la traza exigida por la guía: estados de programación dinámica, etapas aceleradas, costos, ganancias marginales y cobertura de auditoría.

Para ejecutar todos los casos y guardar una evidencia consolidada:

```powershell
python scripts/run_cases.py data/casos_profesora --output resultados/casos_profesora.json
```

La salida de cada caso incluye tiempo, verificación de restricciones y trazas
de programación dinámica y auditoría.

Para validar empíricamente el voraz frente al óptimo por fuerza bruta:

```powershell
python scripts/validate_greedy.py
```

Para comparar el DAG exacto con una instancia donde la heurística no es óptima:

```powershell
python scripts/validate_dag.py |
  Set-Content -Encoding utf8 resultados/control_dag_g3.json
```

Este comando valida también el control DAG obligatorio de G3 con presupuesto
`B = 4` y comprueba los resultados esperados: heurística `{B}` con duración 35
y óptimo `{C}` con duración 28. La traza muestra la ruta crítica seleccionada
en cada paso; si hay empate entre rutas, se escoge la lexicográficamente menor.
El JSON conserva las duraciones medidas de la solución exacta y la heurística.
El caso es determinista y no utiliza aleatoriedad.

Para regenerar las mediciones de complejidad y sus gráficas:

```powershell
python scripts/run_experiments.py
```

El experimento de presupuesto conjunto mide cinco tamaños y compara los
tiempos con `O(m * 2^r + n * B)`. Requiere instalar `matplotlib` como se indica
en los requisitos. La variante DAG mide seis tamaños para la ruta crítica,
el algoritmo exacto y la heurística, y los contrasta con `O(n + m)`,
`O(2^n * (n + m))` y `O(n * (n + m))`, respectivamente.

El archivo `entrada_G3_mochila_20_nodos.json` es un caso de ejemplo
suministrado para probar el algoritmo. Acepta el formato específico de la
entrada y se puede reproducir con:

```powershell
python scripts/run_case.py entrada_G3_mochila_20_nodos.json |
  Set-Content -Encoding utf8 resultados/entrada_G3_mochila_20_nodos.json
```

La evidencia generada está en `resultados/entrada_G3_mochila_20_nodos.json`.
Para verla en forma de tabla, ejecutar:

```powershell
python scripts/generate_summary.py resultados/entrada_G3_mochila_20_nodos.json `
  --csv resultados/entrada_G3_mochila_20_nodos_resumen.csv `
  --markdown resultados/entrada_G3_mochila_20_nodos_resumen.md
```

## Formato de caso

```json
{
  "name": "caso_01",
  "budget": 10,
  "stages": [
    {"name": "S1", "duration": 12, "cost": 4, "reduction": 5}
  ],
  "risks": ["sesgo", "datos", "formato"],
  "interactions": [
    {"name": "I1", "risks": ["sesgo", "datos"], "cost": 3}
  ],
  "combined_budget": 12
}
```

`cost` en las interacciones se usa para la variante ponderada y el presupuesto
conjunto; la primera parte usa `budget`, `stages[].cost` y
`stages[].reduction`.

## Estructura

- `informe_tecnico.md`: formalización, reducciones y complejidad.
- `manual_tecnico.md`: arquitectura, formatos, ejecución y limitaciones.
- `src/ruta.py`: algoritmos y validaciones.
- `scripts/run_demo.py`: demostración con una instancia conocida.
- `scripts/run_case.py`: ejecución de casos externos.
- `scripts/run_cases.py`: ejecución consolidada de todos los casos JSON.
- `scripts/validate_greedy.py`: comparación experimental voraz/óptimo.
- `scripts/validate_dag.py`: comparación exacta/heurística del DAG.
- `scripts/benchmark.py`: experimentación con tamaños crecientes.
- `tests/`: pruebas automatizadas.
- `data/casos_profesora/`: ubicación opcional para casos externos autorizados.
- `entrada_G3_mochila_20_nodos.json`: entrada de ejemplo suministrada.
- `resultados/entrada_G3_mochila_20_nodos.json`: evidencia reproducible del ejemplo.
- `resultados/control_dag_g3.json`: evidencia cronometrada del control DAG obligatorio.
