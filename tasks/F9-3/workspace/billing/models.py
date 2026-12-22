from dataclasses import dataclass


@dataclass
class Line:
    name: str
    cents: int
    qty: int
    kind: str = "item"      # "item" or "shipping"
