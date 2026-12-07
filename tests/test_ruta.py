import unittest

from src.ruta import (
    DagStage,
    Interaction,
    Stage,
    accelerate_exact,
    audit_greedy,
    audit_optimal_cardinality,
    audit_weighted_cost,
    combined_budget,
    dag_exact,
    dag_greedy,
)


class RutaTests(unittest.TestCase):
    def test_acceleration_respects_budget_and_finds_optimum(self):
        stages = [
            Stage("A", 10, 3, 5),
            Stage("B", 10, 4, 6),
            Stage("C", 10, 5, 10),
        ]
        result = accelerate_exact(stages, 7)
        self.assertEqual(result["reduction"], 11)
        self.assertEqual(result["total_cost"], 7)
        self.assertEqual([stage.name for stage in result["selected"]], ["A", "B"])

    def test_greedy_covers_all_risks(self):
        interactions = [
            Interaction("I1", frozenset({"a", "b"})),
            Interaction("I2", frozenset({"c"})),
            Interaction("I3", frozenset({"a"})),
        ]
        result = audit_greedy(interactions, {"a", "b", "c"})
        self.assertTrue(result["feasible"])
        self.assertEqual(result["covered"], {"a", "b", "c"})
        self.assertEqual([item.name for item in result["selected"]], ["I1", "I2"])

    def test_reports_infeasible_cover(self):
        result = audit_greedy([Interaction("I1", frozenset({"a"}))], {"a", "b"})
        self.assertFalse(result["feasible"])

    def test_weighted_variant_minimizes_cost_per_marginal_risk(self):
        interactions = [
            Interaction("cheap", frozenset({"a"}), 1),
            Interaction("bundle", frozenset({"b", "c"}), 2),
            Interaction("expensive", frozenset({"a", "b", "c"}), 10),
        ]
        result = audit_weighted_cost(interactions, {"a", "b", "c"})
        self.assertTrue(result["feasible"])
        self.assertEqual(result["total_cost"], 3)

    def test_combined_budget_uses_exact_audit_cost_before_acceleration(self):
        result = combined_budget(
            [Stage("S1", 10, 3, 5)],
            [Interaction("I1", frozenset({"a"}), 2)],
            {"a"},
            5,
        )
        self.assertTrue(result["feasible"])
        self.assertEqual(result["audit"]["total_cost"], 2)
        self.assertEqual(result["acceleration"]["total_cost"], 3)

    def test_dag_exact_and_greedy_return_valid_solutions(self):
        stages = [
            DagStage("A", 5, 2, 2),
            DagStage("B", 8, 3, 4),
            DagStage("C", 4, 2, 3),
        ]
        edges = [("A", "B"), ("A", "C")]
        exact = dag_exact(stages, edges, 3)
        greedy = dag_greedy(stages, edges, 3)
        self.assertEqual(exact["duration"], 9)
        self.assertLessEqual(exact["total_cost"], 3)
        self.assertLessEqual(greedy["total_cost"], 3)

    def test_exact_dag_on_a_chain_matches_knapsack(self):
        stages = [
            Stage("A", 10, 4, 5),
            Stage("B", 8, 3, 4),
            Stage("C", 9, 6, 8),
        ]
        budget = 7
        acceleration = accelerate_exact(stages, budget)
        dag_stages = [
            DagStage(stage.name, stage.duration, stage.cost, stage.reduction)
            for stage in stages
        ]
        edges = [("A", "B"), ("B", "C")]

        dag = dag_exact(dag_stages, edges, budget)

        self.assertEqual(dag["duration"], acceleration["duration"])
        self.assertEqual(dag["total_cost"], acceleration["total_cost"])
        self.assertEqual(dag["selected"], [stage.name for stage in acceleration["selected"]])

    def test_dag_heuristic_counterexample_is_not_optimal(self):
        stages = [
            DagStage("S0", 5, 2, 4),
            DagStage("S1", 4, 4, 1),
            DagStage("S2", 7, 5, 6),
        ]
        edges = [("S0", "S2"), ("S1", "S2")]
        exact = dag_exact(stages, edges, 6)
        greedy = dag_greedy(stages, edges, 6)
        self.assertGreater(greedy["duration"], exact["duration"])

    def test_greedy_is_compared_with_small_instance_optimum(self):
        interactions = [
            Interaction("I1", frozenset({"a", "b"})),
            Interaction("I2", frozenset({"c"})),
            Interaction("I3", frozenset({"a", "c"})),
        ]
        greedy = audit_greedy(interactions, {"a", "b", "c"})
        optimal = audit_optimal_cardinality(interactions, {"a", "b", "c"})
        self.assertGreaterEqual(len(greedy["selected"]), len(optimal["selected"]))

    def test_g3_mandatory_dag_control(self):
        stages = [
            DagStage("A", 10, 5, 2),
            DagStage("B", 10, 1, 5),
            DagStage("C", 12, 4, 12),
            DagStage("D", 8, 5, 1),
        ]
        edges = [("A", "B"), ("A", "C"), ("B", "C"), ("C", "D")]
        exact = dag_exact(stages, edges, 4)
        greedy = dag_greedy(stages, edges, 4)
        self.assertEqual(exact["selected"], ["C"])
        self.assertEqual(exact["duration"], 28)
        self.assertEqual(greedy["selected"], ["B"])
        self.assertEqual(greedy["duration"], 35)

    def test_dag_greedy_uses_lexicographically_first_critical_path(self):
        stages = [
            DagStage("A", 1, 10, 0),
            DagStage("B", 5, 1, 1),
            DagStage("C", 5, 1, 2),
            DagStage("D", 1, 10, 0),
        ]
        edges = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")]
        result = dag_greedy(stages, edges, 1)

        self.assertEqual(result["trace"][0]["critical_path"], ["A", "B", "D"])
        self.assertEqual(result["selected"], ["B"])

    def test_dag_greedy_tiebreak_by_reduction_then_index(self):
        # Misma razon d_i/c_i = 1.0, pero S0 tiene mayor reduccion (4 > 2)
        stages = [
            Stage("S1", 10, 2, 2),
            Stage("S0", 10, 4, 4),
        ]
        edges = [("S1", "S0")]
        greedy = dag_greedy(stages, edges, 4)
        self.assertEqual(greedy["selected"], ["S0"])

        # Misma razon y misma reduccion: gana el menor indice en stages (S1 esta en indice 0)
        stages_idx = [
            Stage("S1", 10, 2, 2),
            Stage("S0", 10, 2, 2),
        ]
        greedy_idx = dag_greedy(stages_idx, [("S1", "S0")], 2)
        self.assertEqual(greedy_idx["selected"], ["S1"])

    def test_combined_budget_exposes_dp_last_row_and_loss(self):
        stages = [Stage("S1", 10, 4, 5), Stage("S2", 8, 3, 4)]
        interactions = [
            Interaction("I1", frozenset({"r1", "r2"}), cost=4),
            Interaction("I2", frozenset({"r1"}), cost=2),
            Interaction("I3", frozenset({"r2"}), cost=2),
        ]
        res = combined_budget(stages, interactions, {"r1", "r2"}, 8)
        self.assertTrue(res["feasible"])
        self.assertIsNotNone(res["dp_last_row"])
        self.assertEqual(len(res["dp_last_row"]), 9)
        self.assertIsNotNone(res["loss_vs_greedy"])
        expected_loss = (
            res["dp_last_row"][8 - res["audit"]["total_cost"]]
            - res["dp_last_row"][8 - res["greedy_audit_cost"]]
        )
        self.assertEqual(res["loss_vs_greedy"], expected_loss)

    def test_combined_budget_supports_each_individual_rule(self):
        stages = [
            Stage("A", 10, 2, 5),
            Stage("B", 8, 3, 7),
            Stage("C", 6, 2, 4),
            Stage("D", 9, 4, 8),
        ]
        interactions = [
            Interaction("I1", frozenset({"a"}), cost=2),
            Interaction("I2", frozenset({"b"}), cost=3),
            Interaction("I3", frozenset({"a", "b"}), cost=6),
        ]
        results = {
            rule: combined_budget(stages, interactions, {"a", "b"}, 9, rule=rule)
            for rule in (1, 2, 3)
        }

        for rule, result in results.items():
            self.assertTrue(result["feasible"])
            self.assertEqual(result["rule"], rule)
            self.assertLessEqual(result["total_cost"], 9)

        self.assertIn("attempted_stage_swaps", results[1]["rule_details"])
        self.assertEqual(results[2]["rule_details"]["audit_plans_compared"], 2)
        self.assertEqual(results[3]["rule_details"]["stage_group"], 2)
        self.assertEqual(
            [stage.name for stage in results[3]["acceleration"]["selected"]],
            ["D"],
        )

    def test_combined_budget_rejects_unknown_individual_rule(self):
        with self.assertRaisesRegex(ValueError, "La regla debe ser 1, 2 o 3"):
            combined_budget([], [], set(), 0, rule=4)

    def test_combined_budget_rule_one_accepts_improving_audit_swap(self):
        result = combined_budget(
            [
                Stage("S1", 10, 3, 6),
                Stage("S2", 10, 2, 4),
            ],
            [
                Interaction("I0", frozenset({"a", "d"}), cost=6),
                Interaction("I1", frozenset({"b"}), cost=4),
                Interaction("I2", frozenset({"b", "c", "d"}), cost=4),
                Interaction("I3", frozenset({"b", "c"}), cost=3),
                Interaction("I4", frozenset({"d"}), cost=6),
                Interaction("I5", frozenset({"c"}), cost=8),
            ],
            {"a", "b", "c", "d"},
            12,
            rule=1,
        )

        self.assertEqual(result["rule_details"]["initial_audit_plan"], "greedy")
        self.assertEqual(result["rule_details"]["accepted_swaps"], 1)
        self.assertEqual(result["acceleration"]["duration"], 14)
        self.assertEqual(
            [item.name for item in result["audit"]["selected"]],
            ["I0", "I3"],
        )


if __name__ == "__main__":
    unittest.main()
