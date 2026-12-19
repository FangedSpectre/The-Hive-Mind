"""Deterministic tools that hive agents can call.

Tools are plain callables with a name, a description, and the keywords that
suggest a task step should use them. Keeping tools deterministic means the
whole pipeline can be tested without network access or a model provider.
"""

from __future__ import annotations

import ast
import operator
import re
from dataclasses import dataclass
from typing import Any, Callable

_BIN_OPS: dict[type[ast.operator], Callable[[Any, Any], Any]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPS: dict[type[ast.unaryop], Callable[[Any], Any]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


class ToolError(RuntimeError):
    """Raised when a tool cannot complete its work."""


def _eval_node(node: ast.AST) -> Any:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        raise ToolError(f"unsupported constant: {node.value!r}")
    if isinstance(node, ast.BinOp):
        op = _BIN_OPS.get(type(node.op))
        if op is None:
            raise ToolError(f"unsupported operator: {type(node.op).__name__}")
        return op(_eval_node(node.left), _eval_node(node.right))
    if isinstance(node, ast.UnaryOp):
        op = _UNARY_OPS.get(type(node.op))
        if op is None:
            raise ToolError(f"unsupported unary operator: {type(node.unaryop).__name__}")
        return op(_eval_node(node.operand))
    raise ToolError(f"unsupported expression element: {type(node).__name__}")


def calculate(expression: str) -> float:
    """Evaluate an arithmetic expression without using eval()."""
    cleaned = expression.strip().rstrip("?.!").strip()
    cleaned = re.sub(r"^(compute|calculate|what\s+is|solve)\s+", "", cleaned, flags=re.I)
    if not cleaned:
        raise ToolError("empty expression")
    try:
        tree = ast.parse(cleaned, mode="eval")
    except SyntaxError as exc:
        raise ToolError(f"cannot parse expression: {cleaned!r}") from exc
    return _eval_node(tree)


def text_stats(text: str) -> dict[str, Any]:
    """Compute basic statistics about a block of text."""
    words = re.findall(r"[A-Za-z']+", text)
    unique = {word.lower() for word in words}
    longest = max(words, key=len) if words else ""
    return {
        "characters": len(text),
        "words": len(words),
        "unique_words": len(unique),
        "longest_word": longest,
    }


def sort_words(text: str) -> list[str]:
    """Return the unique words in the text, sorted alphabetically."""
    return sorted({word.lower() for word in re.findall(r"[A-Za-z']+", text)})


def _quoted(text: str) -> str:
    match = re.search(r"['\"](.+?)['\"]", text)
    return match.group(1) if match else text


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    keywords: tuple[str, ...]
    func: Callable[[str], Any]

    def matches(self, step: str) -> int:
        """Score how well this tool fits a step. Higher is better."""
        lowered = step.lower()
        score = sum(1 for keyword in self.keywords if keyword in lowered)
        if re.search(r"\d\s*[-+*/%]", lowered) or "compute" in lowered:
            if self.name == "calculate":
                score += 2
        return score

    def run(self, step: str) -> Any:
        if self.name == "calculate":
            return self.func(step)
        if self.name == "text_stats":
            return self.func(_quoted(step))
        if self.name == "sort_words":
            return self.func(_quoted(step))
        raise ToolError(f"tool {self.name!r} has no runner")


REGISTRY: dict[str, Tool] = {
    "calculate": Tool(
        name="calculate",
        description="Evaluate an arithmetic expression",
        keywords=("compute", "calculate", "sum", "multiply", "arithmetic"),
        func=calculate,
    ),
    "text_stats": Tool(
        name="text_stats",
        description="Count characters, words, and unique words",
        keywords=("count", "stats", "how many words", "statistics"),
        func=text_stats,
    ),
    "sort_words": Tool(
        name="sort_words",
        description="List the unique words in alphabetical order",
        keywords=("sort", "alphabetical", "alphabetize", "order the words"),
        func=sort_words,
    ),
}


def select_tool(step: str) -> Tool | None:
    """Pick the best matching tool for a step, or None if nothing fits."""
    scored = [(tool.matches(step), tool) for tool in REGISTRY.values()]
    scored = [(score, tool) for score, tool in scored if score > 0]
    if not scored:
        return None
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[0][1]
