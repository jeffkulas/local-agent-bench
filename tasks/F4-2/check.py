from pathlib import Path
from checks import *  # noqa: F401,F403


def check(ws, fixture):
    got = number(read(ws, "answer.txt"))
    return close(got, 2, 0), f"answer {got}, expected 2"
