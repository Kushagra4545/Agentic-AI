import ast
from pathlib import Path

from backend.tools.file_tools import (
    list_files,
    read_file,
    _read_text
)

from backend.tools.path_utils import resolve_repo_path

class SymbolVisitor(ast.NodeVisitor):

    def __init__(self):
        self.symbols = []
        self.scope = []

    def _visit_symbol(self, node, kind):

        qualified_name = ".".join(
            self.scope + [node.name]
        )

        start_line = min(
            [node.lineno] + 
            [d.lineno for d in node.decorator_list]
        )

        self.symbols.append({
            "name": node.name,
            "qualified_name": qualified_name,
            "kind": kind,
            "start_line": start_line,
            "end_line": node.end_lineno
        })

        self.scpoe.append(node.name)

        self.generic_visit(node)

        self.scope.pop()

    def visit_FunctionDef(self, node):

        self._visit_symbol(node, "function")

    def visit_AsyncFunctionDef(self, node):

        self._visit_symbol(node, "async_function")

    def visit_ClassDef(self, node):

        self._visit_symbol(node, "class")


def extract_symbols(source: str) -> list[dict]:

    tree = ast.parse(source)

    visitor = SymbolVisitor()

    visitor.visit(tree)

    return visitor.symbols



def extract_imports(source: str) -> list[dict]:

    tree = ast.parse(source)

    imports = []

    for node in ast.walk(tree):

        if isinstance(node, ast.Import):

            for alias in node.names:

                imports.append({
                    "module": alias.name,
                    "alias": alias.asname,
                    "line": node.lineno
                })

        elif isinstance(node, ast.ImportFrom):

            module = "." * node.level + (node.module or "")

            for alias in node.names:

                imports.append({
                    "module": module,
                    "name": alias.name,
                    "alias": alias.asname,
                    "line": node.lineno
                })

    return imports



def build_code_index(
    repo_path: Path,
    max_files: int = 300
) -> dict:

    python_files = [
        file for file in list_files(repo_path)
        if file.endswith(".py")
    ]

    symbols = []
    failed_files = []

    for file in python_files[:max_files]:

        try:

            path = resolve_repo_path(repo_path, file)

            source = _read_text(path)

            file_symbols = extract_symbols(source)

            for symbol in file_symbols:

                symbols.append({
                    **symbol,
                    "file": file
                })

        except (ValueError, OSError, SyntaxError):

            failed_files.append(file)

    return {
        "symbols": symbols,
        "failed_files": failed_files,
        "truncated": len(python_files) > max_files
    }


def find_symbol(
    repo_path: Path,
    query: str,
    max_results: int = 20
) -> dict:

    query = query.strip().casefold()

    if not query:
        raise ValueError("Search query cannot be empty")

    index = build_code_index(repo_path)

    matches = []

    for symbol in index["symbols"]:

        name = symbol["name"].casefold()

        qualified = symbol["qualified_name"].casefold()

        if query == qualified or query == name:
            score = 3

        elif name.startswith(query):
            score = 2

        elif query in qualified:
            score = 1

        else:
            continue

        matches.append({
            **symbol,
            "score": score
        })

    matches.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return {
        "matches": matches[:max_results],
        "index_truncated": index["truncated"],
        "failed_files": len(index["failed_files"])
    }


def get_function_source(
    repo_path: Path,
    file_path: str,
    function_name: str
) -> dict:

    path = resolve_repo_path(
        repo_path,
        file_path
    )

    source = _read_text(path)

    symbols = extract_symbols(source)

    matches = [
        symbol for symbol in symbols
        if symbol["kind"] in {
            "function",
            "async_function"
        }
        and function_name in {
            symbol["name"],
            symbol["qualified_name"]
        }
    ]

    if not matches:
        raise ValueError("Function not found")

    if len(matches) > 1:
        raise ValueError("Function name is ambiguous")

    symbol = matches[0]

    end_line = min(
        symbol["end_line"],
        symbol["start_line"] + 119
    )

    return {
        "function": symbol["qualified_name"],
        "source": read_file(
            repo_path,
            file_path,
            symbol["start_line"],
            end_line
        ),
        "truncated": end_line < symbol["end_line"]
    }