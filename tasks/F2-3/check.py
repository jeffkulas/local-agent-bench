from pathlib import Path
from checks import *  # noqa: F401,F403


import ast


def check(ws, fixture):
    src = read(ws, "csvline.py") or ""
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return False, f"csvline.py does not parse: {e}"
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in n.names] + ([n.module] if isinstance(n, ast.ImportFrom) and n.module else [])
            if any(x and x.split(".")[0] == "csv" for x in names):
                return False, "uses the csv module"
    return hidden_pytest(ws, {"test_h.py": r'''
from csvline import split_csv_line as s
def test_h():
    assert s('a,"b,c",d') == ['a', 'b,c', 'd']
    assert s('"say ""hi""",x') == ['say "hi"', 'x']
    assert s('a,,b') == ['a', '', 'b']
    assert s('') == ['']
    assert s('x') == ['x']
    assert s('"",1') == ['', '1']
    assert s('a,') == ['a', '']
    assert s('"a,b,c"') == ['a,b,c']
'''})
