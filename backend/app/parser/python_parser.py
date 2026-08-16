from tree_sitter import Language, Parser
import tree_sitter_python as ts_python


class PythonParser:

    def __init__(self):

        self.language = Language(
            ts_python.language()
        )

        self.parser = Parser(
            self.language
        )

    def parse(self, source_code: str):

        source_bytes = source_code.encode("utf-8")

        tree = self.parser.parse(source_bytes)

        return tree

    def extract_symbols(
        self,
        source_code: str,
    ) -> list[dict]:

        tree = self.parse(source_code)

        symbols = []

        self._walk_tree(
            node=tree.root_node,
            source_code=source_code,
            symbols=symbols,
        )

        return symbols

    def _walk_tree(
        self,
        node,
        source_code: str,
        symbols: list[dict],
        parent_class: str | None = None,
    ):

        if node.type == "class_definition":

            name_node = node.child_by_field_name("name")

            if name_node:

                class_name = source_code[
                    name_node.start_byte:name_node.end_byte
                ]

                symbols.append(
                    {
                        "type": "class",
                        "name": class_name,
                        "parent": None,
                        "start_line": node.start_point.row + 1,
                        "end_line": node.end_point.row + 1,
                        "start_byte": node.start_byte,
                        "end_byte": node.end_byte,
                    }
                )

                for child in node.children:

                    self._walk_tree(
                        node=child,
                        source_code=source_code,
                        symbols=symbols,
                        parent_class=class_name,
                    )

                return

        if node.type == "function_definition":

            name_node = node.child_by_field_name("name")

            if name_node:

                function_name = source_code[
                    name_node.start_byte:name_node.end_byte
                ]

                symbol_type = (
                    "method"
                    if parent_class
                    else "function"
                )

                symbols.append(
                    {
                        "type": symbol_type,
                        "name": function_name,
                        "parent": parent_class,
                        "start_line": node.start_point.row + 1,
                        "end_line": node.end_point.row + 1,
                        "start_byte": node.start_byte,
                        "end_byte": node.end_byte,
                    }
                )

        for child in node.children:

            self._walk_tree(
                node=child,
                source_code=source_code,
                symbols=symbols,
                parent_class=parent_class,
            )