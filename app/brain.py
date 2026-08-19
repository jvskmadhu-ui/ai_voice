"""Small, dependency-free conversational brain for the assistant."""
from __future__ import annotations
import ast
import datetime as dt
import operator
import re


class AssistantBrain:
    def __init__(self, max_history: int = 12) -> None:
        self.max_history = max_history

    def reply(self, message: str, history: list[dict] | None = None) -> str:
        text = message.strip()
        if not text: return "I didn't catch that. Please try again."
        lower = text.lower()
        if any(greeting in lower for greeting in ("hello", "hi ", "hey", "good morning", "good evening")):
            return "Hello! I’m Ava, your voice assistant. What can I help you with?"
        if "your name" in lower: return "I’m Ava, your AI voice assistant."
        if "what can you do" in lower or "help" == lower:
            return "I can chat with you, calculate expressions, tell you the time and date, and remember our recent conversation."
        if "time" in lower: return f"It is {dt.datetime.now().strftime('%I:%M %p')}."
        if "date" in lower or "day is it" in lower: return f"Today is {dt.datetime.now().strftime('%A, %B %d, %Y')}."
        expression = self._find_expression(text)
        if expression:
            try: return f"The answer is {self._calculate(expression)}."
            except (ValueError, ZeroDivisionError): return "I can only calculate basic arithmetic expressions."
        return f"You said: {text}. " + ("I’m here to help. Ask me about the time, date, or a calculation." if history else "How would you like me to help?")

    @staticmethod
    def _find_expression(text: str) -> str | None:
        match = re.search(r"(?:calculate|what is|compute)?\s*([\d\s+\-*/().]{3,})", text.lower())
        return match.group(1).strip() if match else None

    @staticmethod
    def _calculate(expression: str) -> int | float:
        allowed = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.USub: operator.neg, ast.UAdd: operator.pos}
        def evaluate(node: ast.AST) -> int | float:
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)): return node.value
            if isinstance(node, ast.UnaryOp) and type(node.op) in allowed: return allowed[type(node.op)](evaluate(node.operand))
            if isinstance(node, ast.BinOp) and type(node.op) in allowed: return allowed[type(node.op)](evaluate(node.left), evaluate(node.right))
            raise ValueError("Unsupported expression")
        return evaluate(ast.parse(expression, mode="eval").body)
