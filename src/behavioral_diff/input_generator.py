
from pathlib import Path

from hypothesis import find, settings, strategies as st
from hypothesis.errors import NoSuchExample

from .differential import DifferentialTester


class HypothesisExplorer:

    def __init__(self):
        self.tester = DifferentialTester()

    def find_counterexample(
        self,
        old_file,
        new_file,
        function_name
    ):

        old_function = self.tester.load_function(
            old_file, function_name
        )

        new_function = self.tester.load_function(
            new_file, function_name
        )

        def behavior_differs(value):

            old_result = self.tester.execute(
                old_function, (value,)
            )

            new_result = self.tester.execute(
                new_function, (value,)
            )

            return (
                old_result["status"] != new_result["status"]
                or old_result["output"] != new_result["output"]
                or old_result["error"] != new_result["error"]
            )

        strategy = st.integers(
            min_value=-10000,
            max_value=10000
        )

        try:

            counterexample = find(
                strategy,
                behavior_differs,
                settings=settings(
                    max_examples=200,
                    derandomize=True,
                    database=None,
                    deadline=None
                )
            )

            old_result = self.tester.execute(
                old_function, (counterexample,)
            )

            new_result = self.tester.execute(
                new_function, (counterexample,)
            )

            return {
                "found": True,
                "input": counterexample,
                "old_result": old_result,
                "new_result": new_result
            }

        except NoSuchExample:

            return {
                "found": False
            }


if __name__ == "__main__":

    root = Path(__file__).resolve().parents[2]

    old_file = root / "examples" / "old_version.py"
    new_file = root / "examples" / "new_version.py"

    explorer = HypothesisExplorer()

    result = explorer.find_counterexample(
        old_file,
        new_file,
        "calculate_discount"
    )

    print("\nHYPOTHESIS BEHAVIORAL EXPLORATION")
    print("=" * 50)

    if result["found"]:

        print("Behavioral difference discovered!")

        print("Counterexample input:", result["input"])

        print(
            "Old output:",
            result["old_result"]["output"]
        )

        print(
            "New output:",
            result["new_result"]["output"]
        )

        print("\nHypothesis successfully found a counterexample.")

    else:

        print("No behavioral difference found in the search.")
