"""Compara la solución exacta del DAG con la heurística en un contraejemplo."""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.ruta import DagStage, dag_exact, dag_greedy


def _solve_with_times(stages, edges, budget):
    start = time.perf_counter()
    exact = dag_exact(stages, edges, budget)
    exact_seconds = time.perf_counter() - start

    start = time.perf_counter()
    greedy = dag_greedy(stages, edges, budget)
    greedy_seconds = time.perf_counter() - start
    return exact, greedy, {
        "exact_seconds": exact_seconds,
        "greedy_seconds": greedy_seconds,
    }


def main() -> None:
    control_stages = [
        DagStage("A", duration=10, cost=5, reduction=2),
        DagStage("B", duration=10, cost=1, reduction=5),
        DagStage("C", duration=12, cost=4, reduction=12),
        DagStage("D", duration=8, cost=5, reduction=1),
    ]
    control_edges = [("A", "B"), ("A", "C"), ("B", "C"), ("C", "D")]
    control_exact, control_greedy, control_timings = _solve_with_times(
        control_stages, control_edges, budget=4
    )

    stages = [
        DagStage("S0", duration=5, cost=2, reduction=4),
        DagStage("S1", duration=4, cost=4, reduction=1),
        DagStage("S2", duration=7, cost=5, reduction=6),
    ]
    edges = [("S0", "S2"), ("S1", "S2")]
    exact, greedy, counterexample_timings = _solve_with_times(
        stages, edges, budget=6
    )
    matches_expected = (
        control_exact["selected"] == ["C"]
        and control_exact["duration"] == 28
        and control_greedy["selected"] == ["B"]
        and control_greedy["duration"] == 35
    )
    print(
        json.dumps(
            {
                "deterministic": True,
                "seed": None,
                "seed_note": "Los casos son fijos y no utilizan aleatoriedad.",
                "mandatory_control": {
                    "budget": 4,
                    "edges": control_edges,
                    "exact": control_exact,
                    "greedy": control_greedy,
                    "timings_seconds": control_timings,
                    "matches_expected": matches_expected,
                },
                "counterexample": {
                    "exact": exact,
                    "greedy": greedy,
                    "timings_seconds": counterexample_timings,
                    "heuristic_is_not_optimal": greedy["duration"] > exact["duration"],
                },
            },
            indent=2,
        )
    )
    if not matches_expected:
        raise SystemExit("El control DAG obligatorio de G3 no coincide con lo esperado.")


if __name__ == "__main__":
    main()
