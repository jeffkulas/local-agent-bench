"""Rule-based categories for records (payee and memo patterns)."""
from __future__ import annotations

import re
from dataclasses import dataclass

DEFAULT_RULES = [
    ("groceries", r"grocery|market|bakery"), ("fuel", r"fuel"), ("utilities", r"water|electric|telecom"),
    ("health", r"pharmacy|clinic|dental|vet"), ("transport", r"transit|parking|shipping"),
    ("shopping", r"hardware|books|office"), ("insurance", r"insurance"), ("fitness", r"gym"),
    ("food out", r"cafe"),
]


@dataclass
class Rule:
    category: str
    pattern: re.Pattern


def compile_rules(rules=DEFAULT_RULES) -> list[Rule]:
    return [Rule(c, re.compile(p, re.I)) for c, p in rules]


def categorize(record, rules: list[Rule] | None = None) -> str:
    for rule in rules or compile_rules():
        if rule.pattern.search(record.payee) or rule.pattern.search(record.memo):
            return rule.category
    return "uncategorized"
