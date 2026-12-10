
import importlib.util
from pathlib import Path


class DifferentialTester:

    def load_function(self, file_path, function_name):

        file_path = Path(file_path).resolve()

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Version file not found: {file_path}"
            )

        module_name = f"behavioral_diff_{file_path.stem}"

        spec = importlib.util.spec_from_file_location(
            module_name, file_path
        )

        if spec is None or spec.loader is None:
            raise ImportError("Could not load Python module")

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        function = getattr(module, function_name, None)

        if not callable(function):
            raise ValueError(
                f"Function '{function_name}' not found in {file_path}"
            )

        return function

    def execute(self, function, inputs):

        try:
            output = function(*inputs)

            return {
                "status": "success",
                "output": output,
                "error": None
            }

        except Exception as error:

            return {
                "status": "error",
                "output": None,
                "error": f"{type(error).__name__}: {error}"
            }

    def compare(
        self,
        old_file,
        new_file,
        function_name,
        test_inputs
    ):

        old_function = self.load_function(
            old_file, function_name
        )

        new_function = self.load_function(
            new_file, function_name
        )

        results = []

        for inputs in test_inputs:

            old_result = self.execute(
                old_function, inputs
            )

            new_result = self.execute(
                new_function, inputs
            )

            same_behavior = (
                old_result["status"] == new_result["status"]
                and old_result["output"] == new_result["output"]
                and old_result["error"] == new_result["error"]
            )

            results.append({
                "inputs": inputs,
                "old_result": old_result,
                "new_result": new_result,
                "behavior_changed": not same_behavior
            })

        return results


if __name__ == "__main__":

    tester = DifferentialTester()

    old_file = "examples/old_version.py"
    new_file = "examples/new_version.py"

    test_inputs = [
        (100,),
        (200,),
        (500,),
        (0,),
        (50,)
    ]

    results = tester.compare(
        old_file,
        new_file,
        "calculate_discount",
        test_inputs
    )

    print("\nBEHAVIORAL DIFF REPORT")
    print("=" * 55)

    changed_count = 0

    for result in results:

        print(f"\nInput: {result['inputs']}")
        print(
            f"Old output: "
            f"{result['old_result']['output']}"
        )
        print(
            f"New output: "
            f"{result['new_result']['output']}"
        )

        if result["behavior_changed"]:
            changed_count += 1
            print("Status: BEHAVIOR CHANGED")
        else:
            print("Status: NO CHANGE")

    print("\n" + "=" * 55)
    print(f"Total test cases: {len(results)}")
    print(f"Behavioral differences: {changed_count}")
    print(
        f"Unchanged cases: {len(results) - changed_count}"
    )
