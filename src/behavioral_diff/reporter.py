
import json
from pathlib import Path


class BehavioralReporter:

    def generate_report(self, analysis):

        report = {
            "project": "Behavioral Diff Engine",
            "report_type": "Behavioral Change Analysis",
            "summary": analysis["summary"],
            "changes": analysis["changes"]
        }

        return report

    def save_report(self, report, output_path):

        output_path = Path(output_path)
        output_path.parent.mkdir(
            parents=True, exist_ok=True
        )

        with output_path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4, default=str)

        return output_path

    def display_report(self, report):

        print("\n" + "=" * 60)
        print("       BEHAVIORAL DIFF ENGINE")
        print("=" * 60)

        print("\nSUMMARY")
        print("-" * 60)

        for key, value in report["summary"].items():
            print(f"{key}: {value}")

        print("\nDETAILED FINDINGS")
        print("-" * 60)

        for change in report["changes"]:

            print(f"\nFunction: {change['function']}")
            print(f"Change type: {change['change_type']}")

            print(
                "Affected callers:",
                change["affected_callers"]
            )

            for finding in change.get("test_results", []):

                print("\nInput:", finding["inputs"])
                print("Old:", finding["old_result"])
                print("New:", finding["new_result"])
                print(
                    "Behavior changed:",
                    finding["behavior_changed"]
                )

            hypothesis = change.get("hypothesis", {})

            if hypothesis.get("found"):
                print(
                    "\nHypothesis counterexample:",
                    hypothesis["input"]
                )

                print(
                    "Old output:",
                    hypothesis["old_result"]["output"]
                )

                print(
                    "New output:",
                    hypothesis["new_result"]["output"]
                )

            print(
                "\nAssessment:",
                change["assessment"]
            )

        print("\n" + "=" * 60)
        print("Report generated successfully.")
