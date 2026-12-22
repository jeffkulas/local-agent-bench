import pytest

from inventory import Inventory


def test_add_remove():
    inv = Inventory()
    inv.add("bolt", 5)
    inv.remove("bolt", 2)
    assert inv.items["bolt"] == 3


def test_remove_too_many():
    inv = Inventory()
    with pytest.raises(ValueError):
        inv.remove("nut")
