# Manual técnico — Proyecto_ADAG3

## Instalación

La solución base y las pruebas usan solo la biblioteca estándar. Para generar
las gráficas de los experimentos, instala `matplotlib`:

```powershell
python --version
python -m pip install -r requirements.txt
```

## Pruebas

```powershell
python -m unittest discover -s tests -v
```

## Demostración

```powershell
python scripts/run_demo.py
```

La demostración imprime JSON con los nombres seleccionados, costos, duración,
riesgos cubiertos y trazas.

## Casos externos

Crear un archivo UTF-8 JSON según este esquema mínimo:

```json
{
  "name": "caso_01",
  "budget": 10,
  "stages": [
    {"name": "S1", "duration": 12, "cost": 4, "reduction": 5}
  ],
  "risks": ["sesgo", "datos"],
  "interactions": [
    {"name": "I1", "risks": ["sesgo", "datos"], "cost": 3}
  ],
  "combined_budget": 12
}
```

Campos del archivo de entrada:

- `name` (opcional): identificador del caso; si se omite, se usa el nombre del archivo.
- `budget` (obligatorio): presupuesto entero no negativo para aceleración.
- `stages` (obligatorio): arreglo de etapas. Cada elemento contiene `name`,
  `duration`, `cost` y `reduction`, enteros no negativos, con
  `reduction <= duration`.
- `risks` (obligatorio): lista de identificadores de riesgos del universo `U`.
- `interactions` (obligatorio): arreglo de candidatos. Cada elemento contiene
  `name`, `risks` (subconjunto de `risks`) y `cost` no negativo. Si se omite
  `cost`, se usa 1.
- `combined_budget` (opcional): presupuesto total para pagar auditoría y
  aceleración; si se omite, se usa `budget`.
- `edges` (opcional): pares `[origen, destino]` que definen precedencias de un
  DAG. Los extremos deben ser nombres de etapas y el grafo no debe tener ciclos.

Todos los nombres de riesgos usados por interacciones deben pertenecer a
`risks`. Para una cobertura factible, la unión de los riesgos de las
interacciones debe ser igual al universo.

El formato de ejemplo del grupo también se acepta directamente:
`entrada_G3_mochila_20_nodos.json`. Contiene `parametros`, `categorias_riesgo`,
`etapas` y `flujo`; el adaptador traduce las etapas y cada variación de auditoría
al esquema anterior. Los campos `presupuesto_aceleracion_B` y
`presupuesto_conjunto_aceleracion_y_auditoria` alimentan, respectivamente,
`budget` y `combined_budget`.
Los campos `numero_etapas` y `numero_categorias_riesgo` son descriptivos; las
cantidades efectivas se determinan contando `etapas` y `categorias_riesgo`.

Para preparar otro archivo en ese formato, cada etapa debe incluir `id`,
`duracion_normal`, `costo_aceleracion`, `reduccion_tiempo_si_acelera` y
`variaciones_auditoria`. Cada variación requiere `id`, `costo` y
`riesgos_cubiertos`, cuyos valores deben ser IDs declarados en
`categorias_riesgo`. El flujo usa objetos `{"origen": "...", "destino": "..."}`.
Cada combinación etapa-variación se convierte en una interacción seleccionable
cuyo nombre es `<id_etapa>_<id_variacion>`.

Ejecutar:

```powershell
python scripts/run_case.py data/casos_profesora/caso_01.json
```

El caso de ejemplo también permite ejecutar explícitamente una regla individual
de presupuesto conjunto (por defecto se usa la regla 1):

```powershell
python scripts/run_case.py entrada_G3_mochila_20_nodos.json --combined-rule 1
python scripts/run_case.py entrada_G3_mochila_20_nodos.json --combined-rule 2
python scripts/run_case.py entrada_G3_mochila_20_nodos.json --combined-rule 3
```

Para guardar la salida de cada ejecución como evidencia:

```powershell
python scripts/run_case.py entrada_G3_mochila_20_nodos.json --combined-rule 1 |
  Set-Content -Encoding utf8 resultados/sustentacion_presupuesto_conjunto_regla_1.json
python scripts/run_case.py entrada_G3_mochila_20_nodos.json --combined-rule 2 |
  Set-Content -Encoding utf8 resultados/sustentacion_presupuesto_conjunto_regla_2.json
python scripts/run_case.py entrada_G3_mochila_20_nodos.json --combined-rule 3 |
  Set-Content -Encoding utf8 resultados/sustentacion_presupuesto_conjunto_regla_3.json
```

La regla 1 busca intercambios de una etapa acelerada o una interacción auditada
que reduzcan la duración sin exceder el presupuesto ni perder cobertura. La
regla 2 compara la cobertura ponderada exacta con la voraz y acelera con el
saldo de cada plan. La regla 3 divide las etapas en dos mitades, acelera cada
mitad con el saldo después de auditar y devuelve la duración menor. La salida
incluye el número de regla y los detalles de la comparación.

La salida se puede redirigir para conservar evidencia:

```powershell
python scripts/run_case.py data/casos_profesora/caso_01.json |
  Set-Content -Encoding utf8 resultados/caso_01.json
```

Para activar el modo DAG, añadir una lista de aristas `[origen, destino]`, por
ejemplo `"edges": [["S1", "S2"]]`, y declarar ambas etapas en `stages`.

La salida de `run_case.py` contiene `elapsed_seconds` y `verification`, además
de las trazas. `run_cases.py` ejecuta todos los JSON de la carpeta y genera una
evidencia consolidada. Si la carpeta no contiene casos oficiales, el comando
termina con un mensaje explícito y no fabrica resultados.

### Contrato de salida JSON

La raíz del objeto de salida incluye:

- `name`, `source`: nombre y ruta del archivo usado.
- `elapsed_seconds`: tiempo medido con `time.perf_counter()`. Incluye los
  cálculos de aceleración, auditoría voraz, auditoría ponderada y presupuesto
  conjunto. Excluye lectura/normalización del archivo, serialización JSON y,
  cuando hay `edges`, el cálculo DAG.
- `acceleration`: `selected` (nombres de etapas), `total_cost`, `reduction`,
  `duration`, `complexity` y `trace`.
- `audit`: selección de cardinalidad mínima aproximada, `total_cost`,
  `covered`, `feasible`, `approximation_bound` y `trace`.
- `weighted_audit`: selección voraz por costo/cobertura marginal, costo,
  cobertura, factibilidad, cota y traza.
- `combined_budget`: plan de auditoría y aceleración construido con la regla
  seleccionada. Si no alcanza el presupuesto, contiene
  `feasible: false`, `audit` y `reason`; si es factible, contiene `audit`,
  `acceleration`, `total_cost`, `remaining_budget`, `greedy_audit_cost`,
  `loss_vs_greedy`, `dp_last_row`, `rule` y `rule_details`. `loss_vs_greedy` es
  la reducción que se pierde al reservar el costo de la cobertura voraz en vez
  del costo óptimo; se calcula consultando la última fila de la DP. Si la
  cobertura voraz no cabe en el presupuesto, el campo es `null`.
  `dp_last_row[b]` contiene la máxima reducción de aceleración alcanzable con
  presupuesto `b`. En `audit` aparecen `selected`, `covered`, `total_cost`,
  `feasible` y `complexity`; `acceleration` tiene el mismo contrato descrito
  arriba.
- `verification`: booleanos `acceleration_budget_respected`,
  `combined_budget_respected`, `audit_covers_all_risks` y
  `weighted_audit_covers_all_risks`.
- `dag` (solo si se proporciona `edges`): resultados `exact` y `greedy`, cada
  uno con `selected`, `total_cost`, `duration`, `critical_path` y `complexity`;
  la solución exacta incluye `feasible` y la heurística incluye `trace`. Cada
  paso de la traza heurística contiene `stage`, `cost`, la `critical_path`
  considerada y las duraciones antes y después de la elección. Entre varias
  rutas críticas de igual duración se usa la lexicográficamente menor.

Cada elemento de `acceleration.trace` corresponde a una pareja etapa/presupuesto
y contiene:

- `stage`, `budget`: etapa y presupuesto considerado.
- `without`, `with`: mejor reducción sin incluir la etapa y al incluirla; `with`
  vale `-1` si su costo supera el presupuesto de ese estado.
- `selected`: indica que incluir la etapa empata o mejora la celda DP; no debe
  confundirse con la reconstrucción final.
- `best`: valor óptimo de la celda. La lista final `acceleration.selected` se
  obtiene reconstruyendo la última fila de la tabla.

Cada elemento de `audit.trace` informa `interaction`, `marginal_risks`,
`cost` y `covered_after`. Cada elemento de `weighted_audit.trace` contiene
además `cost_per_new_risk`. Así se puede seguir la selección y verificar qué
riesgos nuevos cubre cada paso. Los conjuntos se serializan como listas
ordenadas.

`run_cases.py` devuelve un arreglo con un objeto de salida por cada archivo
JSON, ordenados por nombre de archivo.

Para el caso de ejemplo, la tabla resumen se regenera con
`scripts/generate_summary.py` en formatos CSV y Markdown; el JSON conserva
las trazas detalladas de todos los estados DP.

## Benchmark

```powershell
python scripts/benchmark.py --output resultados/benchmark.csv
```

El benchmark usa una semilla fija para que los resultados sean reproducibles.
La medición debe hacerse en el mismo equipo y sin comparar ejecuciones de
hardware distinto como si fueran una prueba de complejidad formal.

## Estructura del código

- `Stage` e `Interaction`: modelos inmutables de entrada.
- `accelerate_exact`: tabla DP, reconstrucción y traza.
- `audit_greedy`: Set Cover voraz y ganancias marginales.
- `audit_weighted_cost`: variante costo por riesgo nuevo.
- `audit_weighted_exact`: cobertura ponderada exacta con programación dinámica
  sobre máscaras de riesgos, usada para calcular el costo mínimo de auditoría
  en el presupuesto conjunto.
- `combined_budget`: divide el presupuesto según la regla individual 1, 2 o 3;
  la regla se selecciona con `--combined-rule`.
- `critical_path_duration`: ruta crítica de un DAG en orden topológico.
- `dag_exact` y `dag_greedy`: solución exacta y heurística para el DAG.
- `run_case.py`: adaptador JSON, sin alterar los algoritmos.

## Variantes adicionales

Un caso con el campo opcional `edges` se interpreta también como un DAG. Las
aristas se expresan como pares `[origen, destino]`; `run_case.py` reporta la
solución exacta por enumeración y la heurística que recalcula la ruta crítica.
La salida normal incluye además `combined_budget`, que calcula la cobertura
ponderada exacta y usa el presupuesto sobrante para acelerar.

`validate_greedy.py` compara el número de interacciones del voraz con el
óptimo por fuerza bruta en instancias pequeñas. La enumeración es evidencia
experimental, no un algoritmo para casos grandes.
`validate_dag.py` valida el control obligatorio de G3 (`B = 4`, aristas
`A→B, A→C, B→C, C→D`) y muestra además un contraejemplo reproducible donde la
heurística DAG no alcanza la solución exacta. El comando de README conserva
resultados, trazas y tiempos en `resultados/control_dag_g3.json`. Los casos de
control están fijados en el código y son deterministas, por lo que no usan
semilla aleatoria. `run_experiments.py` genera mediciones en seis tamaños para
ruta crítica, DAG exacto y heurístico y compara los tiempos con sus respectivos
modelos `O(n + m)`, `O(2^n(n + m))` y `O(n(n + m))`; requiere `matplotlib`.

## Limitaciones conocidas

- La solución base trabaja con etapas en serie; el modo DAG se usa cuando el
  caso incluye `edges`.
- La solución DAG exacta es exponencial y solo es adecuada para instancias
  pequeñas; la heurística no garantiza optimalidad.
- La auditoría reporta inviabilidad cuando algún riesgo no puede cubrirse.
- La cobertura ponderada exacta usa `O(m * 2^r)` estados, donde `m` es el
  número de interacciones y `r` el número de riesgos; para muchos riesgos se
  debe usar el algoritmo operativo voraz ponderado.
- Los tiempos dependen del equipo; la evidencia debe conservar la configuración
  usada.
- Los casos oficiales deben agregarse sin incluir información privada fuera del
  repositorio autorizado.
