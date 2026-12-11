
from pathlib import Path
from tempfile import TemporaryDirectory

from .differential import DifferentialTester


SCENARIOS = {
    "discount": {
        "title": "Discount Anomaly",
        "category": "Financial Logic",
        "description": "A discount rate changes from 10% to 20%.",
        "function": "calculate_discount",
        "parameter": "price",
        "default_input": 100,
        "min_input": 0,
        "max_input": 10000,
        "old_code": """
def calculate_discount(price):
    return price * 0.10
""",
        "new_code": """
def calculate_discount(price):
    return price * 0.20
""",
        "impact": "Customers may receive a different discount."
    },

    "shipping": {
        "title": "Shipping Threshold",
        "category": "Business Logic",
        "description": "Free shipping now starts at a higher purchase amount.",
        "function": "shipping_fee",
        "parameter": "amount",
        "default_input": 750,
        "min_input": 0,
        "max_input": 5000,
        "old_code": """
def shipping_fee(amount):
    if amount >= 500:
        return 0
    return 50
""",
        "new_code": """
def shipping_fee(amount):
    if amount >= 1000:
        return 0
    return 50
""",
        "impact": "Customers near the threshold may pay unexpected shipping fees."
    },

    "rounding": {
        "title": "Rounding Anomaly",
        "category": "Numerical Logic",
        "description": "The precision of a calculated total changes.",
        "function": "calculate_total",
        "parameter": "amount",
        "default_input": 12.75,
        "min_input": 0,
        "max_input": 10000,
        "old_code": """
def calculate_total(amount):
    return round(amount, 2)
""",
        "new_code": """
def calculate_total(amount):
    return round(amount, 0)
""",
        "impact": "Financial calculations may lose decimal precision."
    },

    "boundary": {
        "title": "Boundary Condition",
        "category": "Input Validation",
        "description": "Scores above 100 are now capped.",
        "function": "process_score",
        "parameter": "score",
        "default_input": 105,
        "min_input": 0,
        "max_input": 200,
        "old_code": """
def process_score(score):
    return score
""",
        "new_code": """
def process_score(score):
    return min(score, 100)
""",
        "impact": "Values above the new limit produce different results."
    }
}


class ScenarioRunner:

    def __init__(self):
        self.tester = DifferentialTester()

    def list_scenarios(self):
        results = []

        for scenario_id, scenario in SCENARIOS.items():
            results.append({
                "id": scenario_id,
                "title": scenario["title"],
                "category": scenario["category"],
                "description": scenario["description"],
                "parameter": scenario["parameter"],
                "default_input": scenario["default_input"],
                "min_input": scenario["min_input"],
                "max_input": scenario["max_input"],
                "impact": scenario["impact"]
            })

        return results

    def run(self, scenario_id, input_value):

        if scenario_id not in SCENARIOS:
            raise ValueError("Unknown scenario")

        scenario = SCENARIOS[scenario_id]

        if isinstance(input_value, bool) or not isinstance(
            input_value, (int, float)
        ):
            raise ValueError("Input must be a number")

        if not scenario["min_input"] <= input_value <= scenario["max_input"]:
            raise ValueError(
                f"Input must be between {scenario['min_input']} "
                f"and {scenario['max_input']}"
            )

        with TemporaryDirectory(prefix="behavioral_diff_") as temp_dir:

            temp_path = Path(temp_dir)

            old_file = temp_path / "old_version.py"
            new_file = temp_path / "new_version.py"

            old_file.write_text(
                scenario["old_code"],
                encoding="utf-8"
            )

            new_file.write_text(
                scenario["new_code"],
                encoding="utf-8"
            )

            results = self.tester.compare(
                old_file,
                new_file,
                scenario["function"],
                [(input_value,)]
            )

        result = results[0]

        old_result = result["old_result"]
        new_result = result["new_result"]

        return {
            "scenario": {
                "id": scenario_id,
                "title": scenario["title"],
                "category": scenario["category"],
                "impact": scenario["impact"]
            },
            "input": {
                scenario["parameter"]: input_value
            },
            "old_result": old_result,
            "new_result": new_result,
            "behavior_changed": result["behavior_changed"],
            "assessment": (
                "BEHAVIORAL DIVERGENCE DETECTED"
                if result["behavior_changed"]
                else "NO DIVERGENCE OBSERVED"
            ),
            "evidence": {
                "old_code": scenario["old_code"].strip(),
                "new_code": scenario["new_code"].strip(),
                "function": scenario["function"]
            }
        }


if __name__ == "__main__":

    runner = ScenarioRunner()

    print("\nBEHAVIORAL DIFF SCENARIO ENGINE")
    print("=" * 45)

    for scenario in runner.list_scenarios():
        print(f"\n{scenario['id']}: {scenario['title']}")

    print("\nRunning discount experiment...")

    result = runner.run("discount", 100)

    print(result["assessment"])
    print("Old output:", result["old_result"]["output"])
    print("New output:", result["new_result"]["output"])
