"""A small, safe calculator for the assistant.

Why a tool for arithmetic: language models predict text, they do not compute.
They often get "(37,895 - 34,857) / 34,857" slightly wrong, and a wrong growth
rate looks just as convincing as a right one. So the model writes the
expression and this code computes it.

Why not Python's eval(): eval runs any Python code. Here the expression is
parsed into a tree first and only numbers, + - * / ** ( ) and a few named
functions are allowed; anything else is rejected with a clear message.
"""

from __future__ import annotations

import ast
import math
import operator

_BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}
_UNARY = {ast.USub: operator.neg, ast.UAdd: operator.pos}
_FUNCTIONS = {"round": round, "abs": abs, "min": min, "max": max}
_MAX_EXPONENT = 100  # enough for growth over n years ((b/a) ** (1/n)); blocks 10 ** 10 ** 10


class CalculationError(ValueError):
    """The expression is not allowed or cannot be computed (message says why)."""


def _evaluate(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY:
        left, right = _evaluate(node.left), _evaluate(node.right)
        if isinstance(node.op, ast.Div) and right == 0:
            raise CalculationError("division by zero")
        if isinstance(node.op, ast.Pow) and abs(right) > _MAX_EXPONENT:
            raise CalculationError(f"exponent larger than {_MAX_EXPONENT}")
        return _BINARY[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
        return _UNARY[type(node.op)](_evaluate(node.operand))
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id in _FUNCTIONS and not node.keywords):
        return _FUNCTIONS[node.func.id](*(_evaluate(arg) for arg in node.args))
    if isinstance(node, ast.Tuple):
        raise CalculationError("write numbers without thousands separators (34176, not 34,176)")
    raise CalculationError(f"not allowed in an expression: {ast.unparse(node)!r}")


def calculate(expression: str) -> float:
    """Compute an arithmetic expression, e.g. "(37895 - 34857) / 34857 * 100"."""
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError as e:
        raise CalculationError(f"not a valid expression ({e.msg})") from None
    try:
        result = _evaluate(tree)
    except (OverflowError, TypeError, ValueError) as e:
        if isinstance(e, CalculationError):
            raise
        raise CalculationError(str(e)) from None
    if isinstance(result, complex) or not math.isfinite(result):
        raise CalculationError("the result is not a real, finite number")
    return result
