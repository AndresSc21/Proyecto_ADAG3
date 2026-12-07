import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class GenerateSummaryTests(unittest.TestCase):
    def test_infeasible_combined_budget_is_written_as_not_feasible(self):
        data = {
            "elapsed_seconds": 0.001,
            "acceleration": {
                "selected": [],
                "total_cost": 0,
                "reduction": 0,
                "duration": 90,
                "trace": [],
            },
            "audit": {"selected": [], "total_cost": 0},
            "weighted_audit": {"selected": ["E1_audit"], "total_cost": 13},
            "combined_budget": {
                "feasible": False,
                "reason": "No hay presupuesto suficiente para una cobertura completa.",
            },
            "verification": {
                "acceleration_budget_respected": True,
                "combined_budget_respected": False,
                "audit_covers_all_risks": True,
                "weighted_audit_covers_all_risks": True,
            },
        }

        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "result.json"
            csv_path = Path(directory) / "summary.csv"
            markdown_path = Path(directory) / "summary.md"
            input_path.write_text(json.dumps(data), encoding="utf-8")

            subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).parents[1] / "scripts" / "generate_summary.py"),
                    str(input_path),
                    "--csv",
                    str(csv_path),
                    "--markdown",
                    str(markdown_path),
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            with csv_path.open(encoding="utf-8", newline="") as file:
                combined_row = next(
                    row
                    for row in csv.DictReader(file)
                    if row["seccion"] == "Presupuesto conjunto"
                )
            markdown = markdown_path.read_text(encoding="utf-8")

        self.assertIn("No factible", combined_row["seleccionados"])
        self.assertEqual(combined_row["costo"], "N/A")
        self.assertEqual(combined_row["reduccion"], "N/A")
        self.assertEqual(combined_row["duracion"], "N/A")
        self.assertEqual(combined_row["factible"], "False")
        self.assertIn("No factible", markdown)


if __name__ == "__main__":
    unittest.main()
