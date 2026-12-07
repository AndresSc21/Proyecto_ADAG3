"""Experimentacion completa y generacion de graficas para la entrega final.

Genera instancias sinteticas reproducibles (semillas fijas) para:
1. Parte 1: Aceleracion exacta DP (O(n * B)) - tiempo vs n * B.
2. Parte 2: Auditoria voraz y ponderada (O(n * r * min(n, r))) - tiempo vs cota teorica.
3. Variante 2: Presupuesto conjunto - perdida de reduccion (voraz vs optimo) usando DP[n][.].
4. Variante 3: Flujo DAG - comparacion experimental de tiempo y calidad entre dag_exact y dag_greedy.
"""

import argparse
import csv
import math
import random
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.ruta import (
    DagStage,
    Interaction,
    Stage,
    accelerate_exact,
    audit_greedy,
    audit_weighted_cost,
    combined_budget,
    critical_path_duration,
    dag_exact,
    dag_greedy,
)


def _write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def experiment_part1(out_dir: Path, plots_dir: Path) -> list[dict]:
    """Mide accelerate_exact en 6 tamanos crecientes y grafica tiempo vs n*B."""
    rows = []
    for n in (20, 40, 80, 120, 160, 220):
        budget = n * 6
        rng = random.Random(2026 + n)
        stages = [
            Stage(f"S{i}", rng.randint(15, 100), rng.randint(1, 10), rng.randint(1, 12))
            for i in range(n)
        ]
        start = time.perf_counter()
        res = accelerate_exact(stages, budget)
        elapsed = time.perf_counter() - start
        rows.append({
            "n": n,
            "budget": budget,
            "n_times_B": n * budget,
            "seconds": elapsed,
            "duration": res["duration"],
        })

    _write_csv(out_dir / "exp_parte1_dp.csv", rows)

    nb_vals = [r["n_times_B"] for r in rows]
    t_vals = [r["seconds"] for r in rows]
    # Escalado lineal de referencia O(n*B) usando el ultimo punto
    scale = t_vals[-1] / nb_vals[-1] if nb_vals[-1] else 0.0
    theo_vals = [nb * scale for nb in nb_vals]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(nb_vals, t_vals, "o-", label="Tiempo medido (s)", linewidth=2)
    ax.plot(nb_vals, theo_vals, "--", label="Referencia teorica O(n * B)", linewidth=1.5)
    ax.set_xlabel("n * B (tamano de la tabla DP)")
    ax.set_ylabel("Tiempo de ejecucion (s)")
    ax.set_title("Parte 1: Aceleracion DP exacta — Medido vs Teorico O(n * B)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(plots_dir / "parte1_dp_complejidad.png", dpi=150)
    plt.close(fig)
    return rows


def experiment_part2(out_dir: Path, plots_dir: Path) -> list[dict]:
    """Mide audit_greedy y audit_weighted_greedy en 6 tamanos crecientes."""
    rows = []
    for n in (20, 40, 80, 120, 160, 220):
        r = max(10, n // 2)
        rng = random.Random(3026 + n)
        risks = [f"R{k}" for k in range(r)]
        interactions = []
        for i in range(n):
            k_cov = rng.randint(2, max(3, r // 3))
            covered = frozenset(rng.sample(risks, k_cov))
            interactions.append(Interaction(f"I{i}", covered, cost=rng.randint(1, 15)))
        # Garantizar factibilidad cubriendo todos los riesgos en la ultima interaccion si falta alguno
        union = {rk for it in interactions for rk in it.risks}
        missing = [rk for rk in risks if rk not in union]
        if missing:
            interactions[-1] = Interaction(
                interactions[-1].name,
                frozenset(set(interactions[-1].risks) | set(missing)),
                cost=interactions[-1].cost,
            )

        t0 = time.perf_counter()
        res_u = audit_greedy(interactions, risks)
        t_u = time.perf_counter() - t0

        t0 = time.perf_counter()
        res_w = audit_weighted_cost(interactions, risks)
        t_w = time.perf_counter() - t0

        theo_ops = n * r * min(n, r)
        rows.append({
            "n": n,
            "r": r,
            "theo_ops": theo_ops,
            "seconds_unweighted": t_u,
            "seconds_weighted": t_w,
            "selected_unweighted": len(res_u["selected"]),
            "cost_weighted": res_w.get("total_cost", res_w.get("cost")),
        })

    _write_csv(out_dir / "exp_parte2_auditoria.csv", rows)

    ops = [row["theo_ops"] for row in rows]
    tu = [row["seconds_unweighted"] for row in rows]
    tw = [row["seconds_weighted"] for row in rows]
    scale = tw[-1] / ops[-1] if ops[-1] else 0.0
    theo = [o * scale for o in ops]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(ops, tu, "o-", label="Voraz no ponderado (s)", linewidth=2)
    ax.plot(ops, tw, "s-", label="Voraz ponderado (s)", linewidth=2)
    ax.plot(ops, theo, "--", label="Referencia teorica O(n * r * min(n, r))", linewidth=1.5)
    ax.set_xlabel("n * r * min(n, r)")
    ax.set_ylabel("Tiempo de ejecucion (s)")
    ax.set_title("Parte 2: Auditoria voraz — Medido vs Teorico")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(plots_dir / "parte2_auditoria_complejidad.png", dpi=150)
    plt.close(fig)
    return rows


def experiment_combined_budget(out_dir: Path, plots_dir: Path) -> list[dict]:
    """Compara perdida de reduccion por exceso de costo del voraz vs optimo a*."""
    rows = []
    for idx, n_stages in enumerate((8, 10, 12, 14, 16), start=1):
        rng = random.Random(4026 + idx)
        stages = [
            Stage(f"S{i}", rng.randint(15, 60), rng.randint(2, 10), rng.randint(2, 12))
            for i in range(n_stages)
        ]
        r = 6
        risks = [f"R{k}" for k in range(r)]
        n_inter = 10
        interactions = []
        for j in range(n_inter):
            covered = frozenset(rng.sample(risks, rng.randint(1, 3)))
            interactions.append(Interaction(f"I{j}", covered, cost=rng.randint(2, 12)))
        union = {rk for it in interactions for rk in it.risks}
        missing = [rk for rk in risks if rk not in union]
        if missing:
            interactions[-1] = Interaction(
                interactions[-1].name,
                frozenset(set(interactions[-1].risks) | set(missing)),
                cost=interactions[-1].cost,
            )

        greedy_audit = audit_weighted_cost(interactions, risks)
        a_greedy = greedy_audit.get("total_cost", greedy_audit.get("cost"))

        total_budget = a_greedy + n_stages * 3
        t0 = time.perf_counter()
        exact_comb = combined_budget(stages, interactions, risks, total_budget)
        elapsed_comb = time.perf_counter() - t0
        a_star = exact_comb["audit"].get("total_cost", exact_comb["audit"].get("cost"))
        red_exact = exact_comb["acceleration"]["reduction"]

        rem_greedy = max(0, total_budget - a_greedy)
        acc_greedy = accelerate_exact(stages, rem_greedy)
        red_greedy = acc_greedy["reduction"]

        loss = exact_comb.get("loss_vs_greedy")
        if loss is None:
            loss = red_exact - red_greedy
        theo_ops = n_inter * (2 ** r) + n_stages * total_budget
        rows.append({
            "instance": idx,
            "n_stages": n_stages,
            "r": r,
            "B_total": total_budget,
            "theo_ops": theo_ops,
            "seconds": elapsed_comb,
            "a_star": a_star,
            "a_greedy": a_greedy,
            "excess_cost": a_greedy - a_star,
            "reduction_exact": red_exact,
            "reduction_with_greedy": red_greedy,
            "reduction_loss": loss,
        })

    _write_csv(out_dir / "exp_variante2_conjunto.csv", rows)

    insts = [r["instance"] for r in rows]
    rex = [r["reduction_exact"] for r in rows]
    rgr = [r["reduction_with_greedy"] for r in rows]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    x = range(len(insts))
    width = 0.35
    ax.bar([i - width / 2 for i in x], rex, width, label="Con auditoria optima a*")
    ax.bar([i + width / 2 for i in x], rgr, width, label="Con auditoria voraz")
    ax.set_xticks(list(x))
    ax.set_xticklabels([f"Inst {i} (n={r['n_stages']})" for i, r in zip(insts, rows)])
    ax.set_ylabel("Reduccion de tiempo lograda")
    ax.set_title("Variante 2: Presupuesto conjunto — Reduccion exacta vs voraz")
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(plots_dir / "variante2_presupuesto_conjunto.png", dpi=150)
    plt.close(fig)

    ops = [r["theo_ops"] for r in rows]
    secs = [r["seconds"] for r in rows]
    scale = secs[-1] / ops[-1] if ops[-1] else 0.0
    theo = [o * scale for o in ops]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(ops, secs, "o-", label="Tiempo medido (s)", linewidth=2)
    ax.plot(ops, theo, "--", label="Referencia teorica O(m*2^r + n*B)", linewidth=1.5)
    ax.set_xlabel("m * 2^r + n * B")
    ax.set_ylabel("Tiempo de ejecucion (s)")
    ax.set_title("Variante 2: Presupuesto conjunto — Tiempo medido vs teorico")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(plots_dir / "variante2_tiempos.png", dpi=150)
    plt.close(fig)
    return rows


def experiment_dag(out_dir: Path, plots_dir: Path) -> list[dict]:
    """Compara ruta crítica, DAG exacto y heurística contra sus cotas en 6 tamaños."""
    rows = []
    for n in (4, 6, 8, 10, 12, 14):
        rng = random.Random(5026 + n)
        stages = [
            DagStage(
                f"S{i}",
                rng.randint(10, 50),
                rng.randint(2, 8),
                rng.randint(2, 10),
            )
            for i in range(n)
        ]
        edges = []
        for u in range(n):
            for v in range(u + 1, n):
                if rng.random() < 0.35:
                    edges.append((f"S{u}", f"S{v}"))
        if not edges and n >= 2:
            edges.append(("S0", "S1"))
        budget = n * 2

        t0 = time.perf_counter()
        critical_duration = critical_path_duration(stages, edges, set())
        t_critical = time.perf_counter() - t0

        t0 = time.perf_counter()
        res_ex = dag_exact(stages, edges, budget)
        t_ex = time.perf_counter() - t0

        t0 = time.perf_counter()
        res_gr = dag_greedy(stages, edges, budget)
        t_gr = time.perf_counter() - t0

        path_ops = n + len(edges)
        exact_ops = (2 ** n) * path_ops
        greedy_ops = n * path_ops
        rows.append({
            "n": n,
            "m": len(edges),
            "budget": budget,
            "theoretical_path_ops": path_ops,
            "theoretical_exact_ops": exact_ops,
            "theoretical_greedy_ops": greedy_ops,
            "seconds_critical_path": t_critical,
            "seconds_exact": t_ex,
            "seconds_greedy": t_gr,
            "critical_path_duration": critical_duration,
            "duration_exact": res_ex["duration"],
            "duration_greedy": res_gr["duration"],
            "gap": res_gr["duration"] - res_ex["duration"],
        })

    _write_csv(out_dir / "exp_variante3_dag.csv", rows)

    series = [
        (
            "Ruta crítica",
            "theoretical_path_ops",
            "seconds_critical_path",
            "O(n + m)",
        ),
        (
            "DAG exacto",
            "theoretical_exact_ops",
            "seconds_exact",
            "O(2^n (n + m))",
        ),
        (
            "DAG heurístico",
            "theoretical_greedy_ops",
            "seconds_greedy",
            "O(n (n + m))",
        ),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    for ax, (title, ops_key, seconds_key, complexity) in zip(axes, series):
        operations = [row[ops_key] for row in rows]
        measured = [row[seconds_key] for row in rows]
        scale = measured[-1] / operations[-1] if operations[-1] else 0.0
        theoretical = [ops * scale for ops in operations]
        ax.plot(operations, measured, "o-", label="Tiempo medido", linewidth=2)
        ax.plot(
            operations,
            theoretical,
            "--",
            label=f"Referencia {complexity}",
            linewidth=1.5,
        )
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("Operaciones teóricas")
        ax.set_ylabel("Tiempo (s)")
        ax.set_title(title)
        ax.legend(fontsize="small")
        ax.grid(True, which="both", alpha=0.3)
    fig.suptitle("Variante 3: DAG — tiempo medido frente a T(n, m)")
    fig.tight_layout()
    fig.savefig(plots_dir / "variante3_dag_tiempos.png", dpi=150)
    plt.close(fig)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="resultados")
    args = parser.parse_args()
    out_dir = Path(args.out_dir)
    plots_dir = out_dir / "graficas"
    plots_dir.mkdir(parents=True, exist_ok=True)

    r1 = experiment_part1(out_dir, plots_dir)
    r2 = experiment_part2(out_dir, plots_dir)
    r3 = experiment_combined_budget(out_dir, plots_dir)
    r4 = experiment_dag(out_dir, plots_dir)

    print(f"Parte 1: {len(r1)} puntos -> {out_dir / 'exp_parte1_dp.csv'}")
    print(f"Parte 2: {len(r2)} puntos -> {out_dir / 'exp_parte2_auditoria.csv'}")
    print(f"Variante 2: {len(r3)} instancias -> {out_dir / 'exp_variante2_conjunto.csv'}")
    print(f"Variante 3: {len(r4)} puntos -> {out_dir / 'exp_variante3_dag.csv'}")
    print(f"Graficas guardadas en {plots_dir}")


if __name__ == "__main__":
    main()
