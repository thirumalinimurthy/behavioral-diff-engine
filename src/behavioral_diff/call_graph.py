
import tree_sitter_python
from tree_sitter import Language, Parser


class CallGraphBuilder:

    def __init__(self):
        self.language = Language(tree_sitter_python.language())
        self.parser = Parser(self.language)

    def build_graph(self, source_code):

        source_bytes = source_code.encode("utf-8")
        tree = self.parser.parse(source_bytes)

        graph = {}
        simple_names = {}

        # Pass 1: Discover all function definitions.
        def find_functions(node, scope=None):

            if scope is None:
                scope = []

            current_scope = scope

            if node.type == "class_definition":
                name = node.child_by_field_name("name")
                if name:
                    current_scope = scope + [
                        name.text.decode("utf-8")
                    ]

            if node.type == "function_definition":
                name = node.child_by_field_name("name")

                if name:
                    function_name = name.text.decode("utf-8")
                    qualified_name = ".".join(
                        current_scope + [function_name]
                    )

                    graph[qualified_name] = set()

                    simple_names.setdefault(
                        function_name, []
                    ).append(qualified_name)

                    current_scope = current_scope + [
                        function_name
                    ]

            for child in node.children:
                find_functions(child, current_scope)

        find_functions(tree.root_node)

        # Pass 2: Identify function calls.
        def find_calls(node, scope=None, active_function=None):

            if scope is None:
                scope = []

            current_scope = scope
            current_function = active_function

            if node.type == "class_definition":
                name = node.child_by_field_name("name")
                if name:
                    current_scope = scope + [
                        name.text.decode("utf-8")
                    ]

            if node.type == "function_definition":
                name = node.child_by_field_name("name")

                if name:
                    function_name = name.text.decode("utf-8")
                    current_function = ".".join(
                        current_scope + [function_name]
                    )
                    current_scope = current_scope + [
                        function_name
                    ]

            # IMPORTANT: Python grammar uses "call".
            if node.type == "call" and current_function:

                function_node = node.child_by_field_name("function")

                if function_node:
                    called_name = function_node.text.decode("utf-8")
                    simple_name = called_name.split(".")[-1]

                    candidates = simple_names.get(simple_name, [])

                    for candidate in candidates:
                        graph[current_function].add(candidate)

            for child in node.children:
                find_calls(
                    child,
                    current_scope,
                    current_function
                )

        find_calls(tree.root_node)

        return graph

    def find_blast_radius(self, graph, changed_function):

        reverse_graph = {
            function: set() for function in graph
        }

        for caller, callees in graph.items():
            for callee in callees:
                if callee in reverse_graph:
                    reverse_graph[callee].add(caller)

        affected = set()
        visited = {changed_function}
        stack = [changed_function]

        while stack:

            current = stack.pop()

            for caller in reverse_graph.get(current, set()):

                if caller not in visited:
                    visited.add(caller)
                    affected.add(caller)
                    stack.append(caller)

        return sorted(affected)


if __name__ == "__main__":

    sample_code = """
def calculate_tax(amount):
    return amount * 0.18

def calculate_total(amount):
    tax = calculate_tax(amount)
    return amount + tax

def generate_invoice(amount):
    return calculate_total(amount)

def greet(name):
    return "Hello " + name
"""

    builder = CallGraphBuilder()
    graph = builder.build_graph(sample_code)

    print("\nFUNCTION CALL GRAPH")
    print("=" * 40)

    for function, calls in graph.items():
        print(f"{function} calls: {sorted(calls)}")

    print("\nBLAST RADIUS")
    print("=" * 40)

    affected = builder.find_blast_radius(
        graph,
        "calculate_tax"
    )

    print("Changed function: calculate_tax")
    print("Affected functions:", affected)
