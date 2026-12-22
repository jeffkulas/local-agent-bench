from pathlib import Path
from checks import *  # noqa: F401,F403

def check(ws, fixture):
    return hidden_pytest(ws, {"test_h.py": r'''
import copy, pytest
from config.merge import merge
def test_basic():
    assert merge({"a": 1, "b": 2}, {"b": 3, "c": 4}) == {"a": 1, "b": 3, "c": 4}
def test_nested():
    assert merge({"db": {"host": "x", "port": 1}}, {"db": {"port": 2}}) == {"db": {"host": "x", "port": 2}}
    assert merge({"a": {"b": {"c": 1, "d": 2}}}, {"a": {"b": {"d": 3}}}) == {"a": {"b": {"c": 1, "d": 3}}}
def test_lists_replace():
    assert merge({"x": [1, 2]}, {"x": [3]}) == {"x": [3]}
def test_append():
    assert merge({"x": [1, 2]}, {"+x": [3]}) == {"x": [1, 2, 3]}
    assert merge({}, {"+x": [3]}) == {"x": [3]}
    assert merge({"a": {"x": [1]}}, {"a": {"+x": [2, 3]}}) == {"a": {"x": [1, 2, 3]}}
def test_append_to_non_list():
    with pytest.raises(TypeError):
        merge({"x": 1}, {"+x": [2]})
def test_none_deletes():
    assert merge({"a": 1, "b": 2}, {"a": None}) == {"b": 2}
    assert merge({"a": {"b": 1, "c": 2}}, {"a": {"c": None}}) == {"a": {"b": 1}}
    assert merge({"a": 1}, {"zz": None}) == {"a": 1}
def test_dict_over_scalar_and_back():
    assert merge({"a": 1}, {"a": {"b": 2}}) == {"a": {"b": 2}}
    assert merge({"a": {"b": 2}}, {"a": 5}) == {"a": 5}
def test_inputs_untouched():
    base = {"a": {"x": [1]}, "b": [1]}
    over = {"a": {"+x": [2]}, "+b": [2]}
    b0, o0 = copy.deepcopy(base), copy.deepcopy(over)
    out = merge(base, over)
    assert base == b0 and over == o0
    out["a"]["x"].append(9)
    assert base["a"]["x"] == [1]
'''})
