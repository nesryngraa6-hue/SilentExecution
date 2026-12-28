"""Safe arithmetic evaluator (no eval)."""
import ast
import operator

OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub,
             ast.Mult: operator.mul, ast.Div: operator.truediv,
             ast.UAdd: operator.pos, ast.USub: operator.neg}


def _walk(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_walk(node.left), _walk(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_walk(node.operand))
    raise ValueError("Unsupported expression")


def calculate(text):
    """Return the result as text, or 'Error' for invalid input."""
    try:
        if len(text) > 100:
            return "Error"
        value = _walk(ast.parse(text.strip(), mode="eval").body)
        return str(int(value)) if value == int(value) else f"{value:.12g}"
    except (SyntaxError, ValueError, ZeroDivisionError, OverflowError, RecursionError):
        return "Error"
