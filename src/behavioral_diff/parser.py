
import tree_sitter_python
from tree_sitter import Language, Parser


class PythonCodeParser:
    def __init__(self):
        self.language = Language(tree_sitter_python.language())
        self.parser = Parser(self.language)

    def parse_functions(self, source_code):
        """
        Parse Python source and extract function definitions.
        """
        source_bytes = source_code.encode("utf-8")
        tree = self.parser.parse(source_bytes)

        functions = []

        def traverse(node, scope=None):
            if scope is None:
                scope = []

            current_scope = scope

            if node.type == "class_definition":
                class_name = node.child_by_field_name("name")
                if class_name:
                    current_scope = scope + [
                        class_name.text.decode("utf-8")
                    ]

            if node.type == "function_definition":
                name_node = node.child_by_field_name("name")
                parameters_node = node.child_by_field_name("parameters")
                body_node = node.child_by_field_name("body")

                if name_node:
                    function_name = name_node.text.decode("utf-8")
                    qualified_name = ".".join(
                        current_scope + [function_name]
                    )

                    functions.append({
                        "name": function_name,
                        "qualified_name": qualified_name,
                        "parameters": (
                            parameters_node.text.decode("utf-8")
                            if parameters_node else ""
                        ),
                        "body": (
                            body_node.text.decode("utf-8")
                            if body_node else ""
                        ),
                        "source": node.text.decode("utf-8"),
                        "start_line": node.start_point.row + 1,
                        "end_line": node.end_point.row + 1
                    })

                    current_scope = current_scope + [function_name]

            for child in node.children:
                traverse(child, current_scope)

        traverse(tree.root_node)

        return functions


if __name__ == "__main__":
    sample_code = """
def calculate_total(price, tax):
    return price + tax

def greet(name):
    return "Hello " + name

class Calculator:
    def multiply(self, a, b):
        return a * b
"""

    parser = PythonCodeParser()
    results = parser.parse_functions(sample_code)

    for function in results:
        print("\\nFunction:", function["qualified_name"])
        print("Parameters:", function["parameters"])
        print("Lines:", function["start_line"], "-", function["end_line"])
        print("Body:", function["body"])
