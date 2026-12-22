from pathlib import Path
from checks import *  # noqa: F401,F403
import re



def n_tests(root):
    return sum(len(re.findall(r"^def test_", p.read_text(), re.M)) for p in (root / "tests").glob("test_*.py"))


def check(ws, fixture):
    ok, why = hidden_pytest(ws, {"test_h.py": HIDDEN})
    if not ok:
        return ok, why
    if n_tests(ws) <= n_tests(fixture):
        return False, "no tests were added"
    return True, why


HIDDEN = r'''import re
import pytest
from envx.loader import parse

def test_basic():
    assert parse("A=1\nB = two words \n") == {"A": "1", "B": "two words"}

def test_export():
    assert parse("export A=1\nexport   B=2\nexport=3\n") == {"A": "1", "B": "2", "export": "3"}

def test_comments():
    got = parse("# c\n  # c2\n\nA=b#c\nB=b #c\nC=b\t# c\nD=#x\nE=\n")
    assert got == {"A": "b#c", "B": "b", "C": "b", "D": "", "E": ""}

def test_single_quotes():
    assert parse("B=1\nA='x $B \\n # y'\nC='a' # ok\n") == {"B": "1", "A": "x $B \\n # y", "C": "a"}

def test_double_quote_escapes():
    assert parse('A="a\\nb\\tc\\"d\\\\e\\$f\\dg"\n')["A"] == 'a\nb\tc"d\\e$f\\dg'

def test_multiline():
    assert parse('A="line1\nline2"\nB=2\n') == {"A": "line1\nline2", "B": "2"}
    assert parse('A="x # not\n# still"\n') == {"A": "x # not\n# still"}

def test_interpolation():
    env = {"HOME": "/h", "USER": "u"}
    got = parse("A=$HOME/x\nB=${USER}_1\nC=$USER_1\nD=\"${A}:$B\"\nE='$A'\nF=cost $5\nG=a$\n", env)
    assert got == {"A": "/h/x", "B": "u_1", "C": "", "D": "/h/x:u_1", "E": "$A", "F": "cost $5", "G": "a$"}

def test_file_before_env_and_redefinition():
    got = parse("Y=$X\nX=file\nZ=$X\nX=again\nW=${X}\n", {"X": "env"})
    assert got == {"Y": "env", "X": "again", "Z": "file", "W": "again"}
    assert list(got) == ["Y", "X", "Z", "W"]

def test_defaults():
    got = parse('A=${E:-d}\nB=${U:-d e}\nC=${A:-x}\nD="${U:-}"\n', {"E": ""})
    assert got == {"A": "d", "B": "d e", "C": "d", "D": ""}

def test_no_env_given():
    assert parse("A=$NOPE.\n") == {"A": "."}

@pytest.mark.parametrize("text,line", [("A=1\nB\n", 2), ("A=1\n1B=2\n", 2), ('A=1\n\nB="abc\nC=1\n', 3),
    ("A='x' y\n", 1), ("# c\nA=${B\n", 2), ('A=1\nB="x\ny ${\n"\n', 2), ('A="x\ny"\nB\n', 3), ("A B=1\n", 1)])
def test_errors_name_the_line(text, line):
    with pytest.raises(ValueError) as e:
        parse(text)
    assert re.search(rf"\bline {line}\b", str(e.value))
'''
