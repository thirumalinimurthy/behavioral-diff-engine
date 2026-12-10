
import inspect
from pathlib import Path

from .parser import PythonCodeParser
from .call_graph import CallGraphBuilder
from .differential import DifferentialTester
from .input_generator import HypothesisExplorer
from .reporter import BehavioralReporter


class BehavioralDiffEngine:

    def __init__(self):

        self.parser = PythonCodeParser()
        self.graph_builder = CallGraphBuilder()
        self.tester = DifferentialTester()
        self.explorer = HypothesisExplorer()
        self.reporter = BehavioralReporter()

    def analyze(self, old_file, new_file):

        old_file = Path(old_file).resolve()
        new_file = Path(new_file).resolve()

        old_source = old_file.read_text(encoding="utf-8")
        new_source = new_file.read_text(encoding="utf-8")

        # Parse both versions.
        old_functions = self.parser.parse_functions(old_source)
        new_functions = self.parser.parse_functions(new_source)

        old_map = {
            f["qualified_name"]: f for f in old_functions
        }

        new_map = {
            f["qualified_name"]: f for f in new_functions
        }

        # Find modified, added and deleted functions.
        changed = []

        for name in sorted(set(old_map) | set(new_map)):

            if name not in old_map:
                changed.append((name, "added"))

            elif name not in new_map:
                changed.append((name, "deleted"))

            elif old_map[name]["source"] != new_map[name]["source"]:
                changed.append((name, "modified"))

        # Build dependency graph from the new version.
        graph = self.graph_builder.build_graph(new_source)

        findings = []

        for name, change_type in changed:

            affected = self.graph_builder.find_blast_radius(
                graph, name
            )

            finding = {
                "function": name,
                "change_type": change_type,
                "affected_callers": affected,
                "test_results": [],
                "hypothesis": {"found": False},
                "assessment": "Not dynamically evaluated"
            }

            # Compare functions that exist in both versions.
            if change_type == "modified":

                old_function = self.tester.load_function(
                    old_file, name.split(".")[-1]
                )

                parameter_count = len(
                    inspect.signature(old_function).parameters
                )

                if parameter_count == 1:

                    test_inputs = [
                        (1,), (10,), (100,), (500,)
                    ]

                    try:
                        results = self.tester.compare(
                            old_file,
                            new_file,
                            name.split(".")[-1],
                            test_inputs
                        )

                        finding["test_results"] = results

                        divergence = any(
                            result["behavior_changed"]
                            for result in results
                        )

                        finding["assessment"] = (
                            "Observed behavioral divergence; "
                            "intent not established"
                            if divergence else
                            "No divergence in supplied inputs; "
                            "not proof of equivalence"
                        )

                        # Search automatically for a counterexample.
                        try:
                            finding["hypothesis"] = (
                                self.explorer.find_counterexample(
                                    old_file,
                                    new_file,
                                    name.split(".")[-1]
                                )
                            )

                        except Exception as error:
                            finding["hypothesis"] = {
                                "found": False,
                                "error": str(error)
                            }

                    except Exception as error:
                        finding["assessment"] = (
                            f"Dynamic comparison unavailable: {error}"
                        )

                else:
                    finding["assessment"] = (
                        "Skipped: initial MVP supports "
                        "single-argument functions only"
                    )

            findings.append(finding)

        summary = {
            "old_functions": len(old_functions),
            "new_functions": len(new_functions),
            "changed_functions": len(changed),
            "modified_functions": sum(
                kind == "modified" for _, kind in changed
            ),
            "added_functions": sum(
                kind == "added" for _, kind in changed
            ),
            "deleted_functions": sum(
                kind == "deleted" for _, kind in changed
            ),
            "observed_divergences": sum(
                any(r["behavior_changed"] for r in f["test_results"])
                or f.get("hypothesis", {}).get("found", False)
                for f in findings
            )
        }

        return {
            "summary": summary,
            "changes": findings
        }

    def run(self, old_file, new_file):

        analysis = self.analyze(old_file, new_file)

        report = self.reporter.generate_report(analysis)

        self.reporter.display_report(report)

        output = self.reporter.save_report(
            report,
            "reports/behavioral_report.json"
        )

        print("\nSaved report:", output)


if __name__ == "__main__":

    root = Path(__file__).resolve().parents[2]

    engine = BehavioralDiffEngine()

    engine.run(
        root / "examples" / "old_version.py",
        root / "examples" / "new_version.py"
    )
