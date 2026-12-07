"""Solución reproducible para el proyecto ADAG G3 (aceleración bajo presupuesto y auditoría).

Contiene las estructuras de datos base y los algoritmos exactos y aproximados
para las dos partes del problema y sus tres variantes obligatorias.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from itertools import combinations
from typing import Iterable, Sequence


@dataclass(frozen=True)
class Stage:
    """Representa una etapa de la cadena con su duración normal, costo y reducción al acelerar."""

    name: str
    duration: int
    cost: int
    reduction: int


@dataclass(frozen=True)
class Interaction:
    """Representa una interacción candidata a auditar, los riesgos que cubre y su costo."""

    name: str
    risks: frozenset[str]
    cost: int = 1


@dataclass(frozen=True)
class DagStage:
    name: str
    duration: int
    cost: int
    reduction: int


@dataclass(frozen=True)
class _AuditPath:
    interaction_index: int
    previous: _AuditPath | None


def _validate_stage(stage: Stage) -> None:
    if stage.duration < 0 or stage.cost < 0 or stage.reduction < 0:
        raise ValueError(f"Valores negativos en la etapa {stage.name}.")
    if stage.reduction > stage.duration:
        raise ValueError(f"La reducción excede la duración en {stage.name}.")


def accelerate_exact(
    stages: Iterable[Stage], budget: int
) -> dict[str, object]:
    """Maximiza la reducción total con Mochila 0/1 y devuelve traza completa."""
    if budget < 0:
        raise ValueError("El presupuesto no puede ser negativo.")
    items = list(stages)
    for stage in items:
        _validate_stage(stage)

    dp = [[0] * (budget + 1) for _ in range(len(items) + 1)]
    decisions: list[dict[str, int | str | bool]] = []
    for i, stage in enumerate(items, start=1):
        for used in range(budget + 1):
            without = dp[i - 1][used]
            with_item = -1
            if stage.cost <= used:
                with_item = dp[i - 1][used - stage.cost] + stage.reduction
            dp[i][used] = max(without, with_item)
            decisions.append(
                {
                    "stage": stage.name,
                    "budget": used,
                    "without": without,
                    "with": with_item,
                    "selected": with_item >= 0 and with_item >= without,
                    "best": dp[i][used],
                }
            )

    selected: list[Stage] = []
    remaining = budget
    for i in range(len(items), 0, -1):
        if dp[i][remaining] != dp[i - 1][remaining]:
            stage = items[i - 1]
            selected.append(stage)
            remaining -= stage.cost
    selected.reverse()
    reduction = dp[-1][-1]
    return {
        "selected": selected,
        "total_cost": sum(stage.cost for stage in selected),
        "reduction": reduction,
        "duration": sum(stage.duration for stage in items) - reduction,
        "trace": decisions,
        "dp_last_row": dp[-1],
        "complexity": f"O({len(items)}*{budget})",
    }


def audit_greedy(
    interactions: Iterable[Interaction], risks: Iterable[str]
) -> dict[str, object]:
    """Set Cover voraz: elige la interacción con mayor cobertura marginal."""
    candidates = list(interactions)
    universe = set(risks)
    max_risk_count = max((len(item.risks) for item in candidates), default=0)
    if any(interaction.cost < 0 for interaction in candidates):
        raise ValueError("El costo de una interacción no puede ser negativo.")
    if not universe:
        return {"selected": [], "covered": set(), "trace": [], "feasible": True}
    if set().union(*(item.risks for item in candidates)) < universe:
        return {
            "selected": [],
            "covered": set(),
            "trace": [],
            "feasible": False,
            "reason": "La unión de interacciones no cubre todos los riesgos.",
        }

    covered: set[str] = set()
    selected: list[Interaction] = []
    trace: list[dict[str, object]] = []
    while covered != universe:
        remaining = universe - covered
        best = max(
            candidates,
            key=lambda item: (len(item.risks & remaining), -item.cost, item.name),
            default=None,
        )
        if best is None or not (best.risks & remaining):
            return {
                "selected": selected,
                "covered": covered,
                "trace": trace,
                "feasible": False,
            }
        marginal = best.risks & remaining
        covered.update(marginal)
        selected.append(best)
        candidates.remove(best)
        trace.append(
            {
                "interaction": best.name,
                "marginal_risks": sorted(marginal),
                "cost": best.cost,
                "covered_after": sorted(covered),
            }
        )
    return {
        "selected": selected,
        "total_cost": sum(item.cost for item in selected),
        "covered": covered,
        "trace": trace,
        "feasible": True,
        "approximation_bound": (
            f"H_{max_risk_count} "
            f"<= 1 + ln({len(universe)})"
        ),
    }


def audit_weighted_cost(
    interactions: Iterable[Interaction], risks: Iterable[str]
) -> dict[str, object]:
    """Variante: minimiza costo usando costo por riesgo nuevo cubierto."""
    candidates = list(interactions)
    universe = set(risks)
    if any(item.cost < 0 for item in candidates):
        raise ValueError("El costo de una interacción no puede ser negativo.")
    covered: set[str] = set()
    selected: list[Interaction] = []
    trace: list[dict[str, object]] = []
    max_risk_count = max((len(item.risks) for item in candidates), default=0)
    if not universe:
        return {
            "selected": [],
            "covered": set(),
            "total_cost": 0,
            "trace": [],
            "feasible": True,
        }
    if set().union(*(item.risks for item in candidates)) < universe:
        return {
            "selected": [],
            "covered": set(),
            "total_cost": 0,
            "trace": [],
            "feasible": False,
            "reason": "La unión de interacciones no cubre todos los riesgos.",
        }
    while covered != universe:
        remaining = universe - covered
        feasible = [item for item in candidates if item.risks & remaining]
        if not feasible:
            return {
                "selected": selected,
                "covered": covered,
                "total_cost": sum(item.cost for item in selected),
                "trace": trace,
                "feasible": False,
            }
        best = min(
            feasible,
            key=lambda item: (
                item.cost / len(item.risks & remaining),
                item.cost,
                item.name,
            ),
        )
        marginal = best.risks & remaining
        covered.update(marginal)
        selected.append(best)
        candidates.remove(best)
        trace.append(
            {
                "interaction": best.name,
                "marginal_risks": sorted(marginal),
                "cost": best.cost,
                "cost_per_new_risk": best.cost / len(marginal),
                "covered_after": sorted(covered),
            }
        )
    return {
        "selected": selected,
        "covered": covered,
        "total_cost": sum(item.cost for item in selected),
        "trace": trace,
        "feasible": True,
        "approximation_bound": (
            f"H_{max_risk_count} "
            f"<= 1 + ln({len(universe)})"
        ),
    }


def audit_weighted_exact(
    interactions: Iterable[Interaction], risks: Iterable[str]
) -> dict[str, object]:
    """Encuentra la cobertura de costo mínimo con DP sobre máscaras de riesgos."""
    candidates = list(interactions)
    universe = set(risks)
    if not universe:
        return {"selected": [], "covered": set(), "total_cost": 0, "feasible": True}
    if set().union(*(item.risks for item in candidates)) < universe:
        return {"selected": [], "covered": set(), "total_cost": 0, "feasible": False}
    ordered_risks = sorted(universe)
    positions = {risk: index for index, risk in enumerate(ordered_risks)}
    full_mask = (1 << len(ordered_risks)) - 1
    states: dict[int, tuple[int, _AuditPath | None]] = {0: (0, None)}
    for index, item in enumerate(candidates):
        item_mask = sum(1 << positions[risk] for risk in item.risks if risk in positions)
        for mask, (cost, path) in list(states.items()):
            new_mask = mask | item_mask
            new_cost = cost + item.cost
            if new_mask not in states or new_cost < states[new_mask][0]:
                states[new_mask] = (
                    new_cost,
                    _AuditPath(index, path),
                )
    if full_mask not in states:
        return {"selected": [], "covered": set(), "total_cost": 0, "feasible": False}
    best_cost, path = states[full_mask]
    indexes = []
    while path is not None:
        indexes.append(path.interaction_index)
        path = path.previous
    indexes.reverse()
    selected = [candidates[i] for i in indexes]
    return {
        "selected": selected,
        "covered": set().union(*(item.risks for item in selected)),
        "total_cost": best_cost,
        "feasible": True,
        "complexity": f"O({len(candidates)}*2^{len(universe)})",
    }


def audit_optimal_cardinality(
    interactions: Iterable[Interaction], risks: Iterable[str]
) -> dict[str, object]:
    """Calcula el óptimo de Set Cover por fuerza bruta para instancias pequeñas."""
    candidates = list(interactions)
    universe = set(risks)
    if not universe:
        return {"selected": [], "covered": set(), "feasible": True}
    for size in range(1, len(candidates) + 1):
        for indexes in combinations(range(len(candidates)), size):
            covered = set().union(*(candidates[i].risks for i in indexes))
            if covered >= universe:
                selected = [candidates[i] for i in indexes]
                return {
                    "selected": selected,
                    "covered": covered,
                    "feasible": True,
                    "complexity": f"O(2^{len(candidates)}*{len(universe)})",
                }
    return {"selected": [], "covered": set(), "feasible": False}


def combined_budget(
    stages: Iterable[Stage],
    interactions: Iterable[Interaction],
    risks: Iterable[str],
    budget: int,
) -> dict[str, object]:
    """Resuelve auditoría ponderada exacta y acelera con el presupuesto restante."""
    audit = audit_weighted_exact(interactions, risks)
    if not audit["feasible"] or audit["total_cost"] > budget:
        return {
            "feasible": False,
            "audit": audit,
            "reason": "No hay presupuesto suficiente para una cobertura completa.",
        }
    acceleration = accelerate_exact(stages, budget - audit["total_cost"])
    full_dp = accelerate_exact(stages, budget)
    dp_last_row = full_dp.get("dp_last_row")
    greedy_audit = audit_weighted_cost(interactions, risks)
    greedy_cost = greedy_audit["total_cost"]
    if dp_last_row is not None and greedy_cost <= budget:
        loss_vs_greedy = dp_last_row[budget - audit["total_cost"]] - dp_last_row[budget - greedy_cost]
    else:
        loss_vs_greedy = None
    return {
        "feasible": True,
        "audit": audit,
        "acceleration": acceleration,
        "total_cost": audit["total_cost"] + acceleration["total_cost"],
        "remaining_budget": budget - audit["total_cost"],
        "dp_last_row": dp_last_row,
        "greedy_audit_cost": greedy_cost,
        "loss_vs_greedy": loss_vs_greedy,
    }


def _validate_dag(stages: Sequence[DagStage], edges: Sequence[tuple[str, str]]) -> None:
    names = {stage.name for stage in stages}
    if len(names) != len(stages):
        raise ValueError("Los nombres de las etapas DAG deben ser únicos.")
    if any(source not in names or target not in names for source, target in edges):
        raise ValueError("Las aristas DAG deben referenciar etapas existentes.")
    for stage in stages:
        if stage.duration < 0 or stage.cost < 0 or stage.reduction < 0:
            raise ValueError(f"Valores negativos en la etapa DAG {stage.name}.")
        if stage.reduction > stage.duration:
            raise ValueError(f"La reducción excede la duración en {stage.name}.")


def _critical_path(
    stages: Sequence[DagStage],
    edges: Sequence[tuple[str, str]],
    accelerated: set[str],
) -> tuple[int, list[str]]:
    """Devuelve la duración máxima y la ruta crítica lexicográficamente menor."""
    _validate_dag(stages, edges)
    names = {stage.name for stage in stages}
    outgoing = {name: [] for name in names}
    indegree = {name: 0 for name in names}
    for source, target in edges:
        outgoing[source].append(target)
        indegree[target] += 1
    queue = deque(name for name, degree in indegree.items() if degree == 0)
    order: list[str] = []
    while queue:
        current = queue.popleft()
        for target in outgoing[current]:
            indegree[target] -= 1
            if indegree[target] == 0:
                queue.append(target)
        order.append(current)
    if len(order) != len(stages):
        raise ValueError("El grafo de etapas contiene un ciclo.")
    by_name = {stage.name: stage for stage in stages}
    duration = {
        name: by_name[name].duration
        - (by_name[name].reduction if name in accelerated else 0)
        for name in names
    }
    longest_from: dict[str, int] = {}
    for name in reversed(order):
        longest_from[name] = duration[name] + max(
            (longest_from[target] for target in outgoing[name]), default=0
        )
    longest = max(longest_from.values(), default=0)
    if not names:
        return 0, []

    current = min(name for name in names if longest_from[name] == longest)
    path = [current]
    path_duration = duration[current]
    while path_duration < longest:
        next_stage = min(
            target
            for target in outgoing[current]
            if path_duration + longest_from[target] == longest
        )
        path.append(next_stage)
        path_duration += duration[next_stage]
        current = next_stage
    return longest, path


def critical_path_duration(
    stages: Sequence[DagStage], edges: Sequence[tuple[str, str]], accelerated: set[str]
) -> int:
    """Calcula la duración de la ruta crítica de un DAG."""
    return _critical_path(stages, edges, accelerated)[0]


def dag_exact(
    stages: Sequence[DagStage], edges: Sequence[tuple[str, str]], budget: int
) -> dict[str, object]:
    """Solución exacta del DAG por enumeración de subconjuntos."""
    if budget < 0:
        raise ValueError("El presupuesto no puede ser negativo.")
    _validate_dag(stages, edges)
    best: tuple[int, int, tuple[str, ...]] | None = None
    for mask in range(1 << len(stages)):
        selected = tuple(
            stage.name for i, stage in enumerate(stages) if mask & (1 << i)
        )
        cost = sum(stage.cost for stage in stages if stage.name in selected)
        if cost > budget:
            continue
        duration = critical_path_duration(stages, edges, set(selected))
        candidate = (duration, cost, selected)
        if best is None or candidate < best:
            best = candidate
    assert best is not None
    return {
        "selected": list(best[2]),
        "total_cost": best[1],
        "duration": best[0],
        "critical_path": _critical_path(stages, edges, set(best[2]))[1],
        "feasible": True,
        "complexity": f"O(2^{len(stages)}*({len(stages)}+{len(edges)}))",
    }


def dag_greedy(
    stages: Sequence[DagStage],
    edges: Sequence[tuple[str, str]],
    budget: int,
    rule: int | None = None,
) -> dict[str, object]:
    """Heurística DAG base o una de las reglas individuales de sustentación."""
    if budget < 0:
        raise ValueError("El presupuesto no puede ser negativo.")
    if rule not in (None, 1, 2, 3):
        raise ValueError("La regla debe ser 1, 2, 3 o None.")
    _validate_dag(stages, edges)
    index_by_name = {stage.name: idx for idx, stage in enumerate(stages)}
    by_name = {stage.name: stage for stage in stages}
    all_names = set(by_name)

    def priority(stage: DagStage) -> tuple[float, int, int]:
        return (
            stage.reduction / stage.cost if stage.cost else float("inf"),
            stage.reduction,
            -index_by_name[stage.name],
        )

    def get_candidates(
        selected: set[str], remaining: int, eligible_names: set[str]
    ) -> tuple[int, list[str], list[DagStage]]:
        duration, critical_path = _critical_path(stages, edges, selected)
        candidates = [
            stage
            for stage in stages
            if stage.name in critical_path
            and stage.name not in selected
            and stage.name in eligible_names
            and stage.cost <= remaining
        ]
        return duration, critical_path, candidates

    def run_greedy(
        eligible_names: set[str],
    ) -> tuple[set[str], list[dict[str, object]]]:
        selected: set[str] = set()
        remaining = budget
        trace: list[dict[str, object]] = []
        while True:
            current_duration, critical_path, candidates = get_candidates(
                selected, remaining, eligible_names
            )
            if not candidates:
                return selected, trace
            best = max(candidates, key=priority)
            selected.add(best.name)
            remaining -= best.cost
            new_duration = critical_path_duration(stages, edges, selected)
            trace.append(
                {
                    "stage": best.name,
                    "cost": best.cost,
                    "critical_path": critical_path,
                    "duration_before": current_duration,
                    "duration_after": new_duration,
                }
            )

    def make_result(
        selected: set[str],
        trace: list[dict[str, object]],
        complexity: str,
    ) -> dict[str, object]:
        final_duration, final_path = _critical_path(stages, edges, selected)
        return {
            "selected": sorted(selected),
            "total_cost": sum(by_name[name].cost for name in selected),
            "duration": final_duration,
            "critical_path": final_path,
            "trace": trace,
            "complexity": complexity,
        }

    if rule is None:
        selected, trace = run_greedy(all_names)
        return make_result(
            selected,
            trace,
            f"O({len(stages)}*({len(stages)}+{len(edges)}))",
        )

    if rule == 1:
        selected, trace = run_greedy(all_names)
        while selected:
            current_duration, critical_path = _critical_path(
                stages, edges, selected
            )
            current_cost = sum(by_name[name].cost for name in selected)
            best_swap: tuple[
                tuple[int, int, tuple[str, ...]], set[str], str, str
            ] | None = None
            for removed_name in sorted(selected):
                removed = by_name[removed_name]
                for candidate in stages:
                    if (
                        candidate.name in selected
                        or candidate.name not in critical_path
                        or current_cost - removed.cost + candidate.cost > budget
                    ):
                        continue
                    swapped = selected - {removed_name} | {candidate.name}
                    new_duration = critical_path_duration(stages, edges, swapped)
                    if new_duration >= current_duration:
                        continue
                    new_cost = current_cost - removed.cost + candidate.cost
                    rank = (new_duration, new_cost, tuple(sorted(swapped)))
                    if best_swap is None or rank < best_swap[0]:
                        best_swap = (rank, swapped, removed_name, candidate.name)
            if best_swap is None:
                break
            rank, selected, removed_name, added_name = best_swap
            trace.append(
                {
                    "action": "swap",
                    "removed_stage": removed_name,
                    "stage": added_name,
                    "cost": by_name[added_name].cost,
                    "critical_path": critical_path,
                    "duration_before": current_duration,
                    "duration_after": rank[0],
                }
            )
        result = make_result(
            selected,
            trace,
            f"O(k*n^2*(n+m)), k<=2^n, n={len(stages)}, m={len(edges)}",
        )
        result["rule"] = 1
        return result

    if rule == 2:
        frontier: list[
            tuple[frozenset[str], int, list[dict[str, object]]]
        ] = [(frozenset(), budget, [])]
        completed: list[tuple[set[str], list[dict[str, object]]]] = []
        while frontier:
            expanded: dict[
                frozenset[str],
                tuple[frozenset[str], int, list[dict[str, object]]],
            ] = {}
            for selected_frozen, remaining, trace in frontier:
                selected = set(selected_frozen)
                _, critical_path, candidates = get_candidates(
                    selected, remaining, all_names
                )
                if not candidates:
                    completed.append((selected, trace))
                    continue
                for candidate in sorted(
                    candidates, key=priority, reverse=True
                )[:2]:
                    next_selected = selected | {candidate.name}
                    next_remaining = remaining - candidate.cost
                    duration_after = critical_path_duration(
                        stages, edges, next_selected
                    )
                    next_trace = trace + [
                        {
                            "stage": candidate.name,
                            "cost": candidate.cost,
                            "critical_path": critical_path,
                            "duration_before": critical_path_duration(
                                stages, edges, selected
                            ),
                            "duration_after": duration_after,
                        }
                    ]
                    state = (frozenset(next_selected), next_remaining, next_trace)
                    expanded[state[0]] = state
            frontier = sorted(
                expanded.values(),
                key=lambda plan: (
                    critical_path_duration(stages, edges, set(plan[0])),
                    budget - plan[1],
                    tuple(sorted(plan[0])),
                ),
            )[:2]
        selected, trace = min(
            completed,
            key=lambda plan: (
                critical_path_duration(stages, edges, plan[0]),
                sum(by_name[name].cost for name in plan[0]),
                tuple(sorted(plan[0])),
            ),
        )
        result = make_result(
            selected,
            trace,
            f"O(n*(n+m+n*log(n))) beam width 2, n={len(stages)}, m={len(edges)}",
        )
        result["rule"] = 2
        result["beam_width"] = 2
        return result

    midpoint = len(stages) // 2
    groups = [
        {stage.name for stage in stages[:midpoint]},
        {stage.name for stage in stages[midpoint:]},
    ]
    alternatives = []
    plans: list[tuple[set[str], list[dict[str, object]]]] = []
    for group_index, eligible_names in enumerate(groups, start=1):
        selected, trace = run_greedy(eligible_names)
        plans.append((selected, trace))
        alternative = make_result(
            selected,
            trace,
            f"O({len(stages)}*({len(stages)}+{len(edges)}))",
        )
        alternatives.append(
            {
                "half": group_index,
                "eligible_stages": sorted(eligible_names),
                "selected": alternative["selected"],
                "total_cost": alternative["total_cost"],
                "duration": alternative["duration"],
            }
        )
    selected, trace = min(
        plans,
        key=lambda plan: (
            critical_path_duration(stages, edges, plan[0]),
            sum(by_name[name].cost for name in plan[0]),
            tuple(sorted(plan[0])),
        ),
    )
    result = make_result(
        selected,
        trace,
        f"O(2*n*(n+m)) for two halves, n={len(stages)}, m={len(edges)}",
    )
    result["rule"] = 3
    result["competing_plans"] = alternatives
    return result
