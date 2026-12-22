from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    got = number(read(ws, "answer.txt"))
    return close(got, 1829.9), f"answer {got}, expected 1829.9"
