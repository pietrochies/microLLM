import ast
import operator
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


app = FastAPI(title="Tool Registry", version="0.1.0")

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
}


class CalculatorRequest(BaseModel):
    expression: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/tools")
def list_tools() -> dict[str, list[dict[str, str]]]:
    return {
        "tools": [
            {
                "name": "calculator",
                "description": "Executa expressoes matematicas simples.",
            }
        ]
    }


@app.post("/tools/calculator/run")
def run_calculator(request: CalculatorRequest) -> dict[str, Any]:
    try:
        result = evaluate_expression(request.expression)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return {
        "tool": "calculator",
        "input": request.expression,
        "result": result,
    }


def evaluate_expression(expression: str) -> float:
    try:
        tree = ast.parse(expression, mode="eval")
        return float(evaluate_node(tree.body))
    except (SyntaxError, TypeError, ZeroDivisionError) as error:
        raise ValueError("Expressao matematica invalida.") from error


def evaluate_node(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)

    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = evaluate_node(node.left)
        right = evaluate_node(node.right)
        return OPERATORS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](evaluate_node(node.operand))

    raise ValueError("A calculadora aceita apenas numeros e operadores +, -, * e /.")

