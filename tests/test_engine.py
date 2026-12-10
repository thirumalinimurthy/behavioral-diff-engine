
from pathlib import Path

from behavioral_diff.parser import PythonCodeParser
from behavioral_diff.call_graph import CallGraphBuilder
from behavioral_diff.differential import DifferentialTester
from behavioral_diff.analyzer import BehavioralDiffEngine


ROOT = Path(__file__).resolve().parents[1]


def test_parser_extracts_functions():
    parser = PythonCodeParser()
    source = """
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
"""
    functions = parser.parse_functions(source)
    names = [f["name"] for f in functions]
    assert "add" in names
    assert "subtract" in names


def test_call_graph_detects_dependencies():
    builder = CallGraphBuilder()
    source = """
def calculate_tax(amount):
    return amount * 0.18

def calculate_total(amount):
    return amount + calculate_tax(amount)

def generate_invoice(amount):
    return calculate_total(amount)
"""
    graph = builder.build_graph(source)
    assert "calculate_tax" in graph["calculate_total"]
    assert "calculate_total" in graph["generate_invoice"]


def test_blast_radius():
    builder = CallGraphBuilder()
    source = """
def first():
    return second()

def second():
    return third()

def third():
    return 10
"""
    graph = builder.build_graph(source)
    affected = builder.find_blast_radius(graph, "third")
    assert set(affected) == {"first", "second"}


def test_differential_testing():
    tester = DifferentialTester()
    results = tester.compare(
        ROOT / "examples/old_version.py",
        ROOT / "examples/new_version.py",
        "calculate_discount",
        [(100,), (200,), (0,)]
    )
    assert results[0]["behavior_changed"] is True
    assert results[1]["behavior_changed"] is True
    assert results[2]["behavior_changed"] is False


def test_integrated_analysis():
    engine = BehavioralDiffEngine()
    result = engine.analyze(
        ROOT / "examples/old_version.py",
        ROOT / "examples/new_version.py"
    )
    assert result["summary"]["modified_functions"] >= 1
    assert result["summary"]["observed_divergences"] >= 1
