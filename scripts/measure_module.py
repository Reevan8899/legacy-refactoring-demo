"""Сравнить структуру модуля до и после рефакторинга с помощью AST."""

import argparse
import ast
from collections import defaultdict
import json
from pathlib import Path


def measure(source):
    """Исключить docstring и координаты при сравнении тел функций."""
    tree = ast.parse(source)
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
    groups = defaultdict(list)
    spans = {}
    external_calls = {}
    for func in functions:
        body = func.body[1:] if ast.get_docstring(func) is not None else func.body
        key = tuple(ast.dump(stmt, include_attributes=False) for stmt in body)
        groups[key].append(func.name)
        spans[func.name] = func.end_lineno - func.lineno + 1
        external_calls[func.name] = sorted({
            node.func.id for node in ast.walk(func)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id in {"open", "print"}
        })
    return {
        "functions": len(functions),
        "public": [f.name for f in functions if not f.name.startswith("_")],
        "lines": spans,
        "identical_bodies": [names for names in groups.values() if len(names) > 1],
        "direct_io": external_calls,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=Path("app/report_generator.py"))
    path = parser.parse_args().source
    print(json.dumps(measure(path.read_text(encoding="utf-8-sig")), indent=2))


if __name__ == "__main__":
    main()
