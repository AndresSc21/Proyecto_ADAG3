import json
import tempfile
import unittest
from pathlib import Path

from scripts.run_case import build_result


class RunCaseTests(unittest.TestCase):
    def test_example_input_format_is_supported(self):
        path = Path(__file__).parents[1] / "entrada_G3_mochila_20_nodos.json"
        result = build_result(str(path))

        self.assertEqual(len(result["acceleration"]["trace"]), 20 * 73)
        self.assertTrue(result["verification"]["acceleration_budget_respected"])
        self.assertTrue(result["verification"]["combined_budget_respected"])
        self.assertTrue(result["verification"]["audit_covers_all_risks"])

    def test_build_result_is_json_serializable_and_verifies_constraints(self):
        case = {
            "name": "prueba",
            "budget": 4,
            "stages": [
                {"name": "S1", "duration": 10, "cost": 4, "reduction": 3}
            ],
            "risks": ["datos"],
            "interactions": [
                {"name": "I1", "risks": ["datos"], "cost": 2}
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "caso.json"
            path.write_text(json.dumps(case), encoding="utf-8")
            result = build_result(str(path))

        json.dumps(result)
        self.assertGreaterEqual(result["elapsed_seconds"], 0)
        self.assertTrue(result["verification"]["acceleration_budget_respected"])
        self.assertTrue(result["verification"]["audit_covers_all_risks"])
        self.assertTrue(result["verification"]["weighted_audit_covers_all_risks"])

    def test_build_result_passes_requested_dag_rule_to_heuristic(self):
        case = {
            "name": "dag_rule",
            "budget": 7,
            "stages": [
                {"name": "S0", "duration": 7, "cost": 7, "reduction": 7},
                {"name": "S1", "duration": 18, "cost": 5, "reduction": 6},
                {"name": "S2", "duration": 19, "cost": 3, "reduction": 8},
            ],
            "risks": ["risk"],
            "interactions": [{"name": "I1", "risks": ["risk"], "cost": 1}],
            "edges": [["S0", "S1"], ["S0", "S2"]],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "dag_rule.json"
            path.write_text(json.dumps(case), encoding="utf-8")

            result = build_result(str(path), dag_rule=1)

        self.assertEqual(result["dag"]["greedy"]["rule"], 1)
        self.assertEqual(result["dag"]["greedy"]["selected"], ["S0"])
        self.assertEqual(result["dag"]["greedy"]["duration"], 19)
