"""Bank importers by name."""
from __future__ import annotations

import importlib

BANKS = ("alder", "birchwood", "cobalt", "dunmore", "elmhurst", "fairview", "glenrock", "hollis", "ironbridge", "juniper", "kestrel", "larkspur", "millbrook", "northgate", "oakmont", "primrose", "quarry", "redfern", "stonegate", "thornbury", "upland", "vale", "westcliff", "yarrow")


def load(bank: str, path):
    """Records from an export of `bank`."""
    if bank not in BANKS:
        raise KeyError(bank)
    return importlib.import_module(f'ledgerkit.importers.{bank}').parse(path)
