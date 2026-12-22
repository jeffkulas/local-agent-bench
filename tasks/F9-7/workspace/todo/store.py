"""Items live in todo.txt in the current folder, one per line: "[ ] text" or "[x] text"."""
from pathlib import Path

FILE = Path("todo.txt")


def load():
    if not FILE.exists():
        return []
    out = []
    for line in FILE.read_text().splitlines():
        if line.strip():
            out.append({"done": line.startswith("[x]"), "text": line[4:]})
    return out


def save(items):
    FILE.write_text("".join(f"[{'x' if i['done'] else ' '}] {i['text']}\n" for i in items))
