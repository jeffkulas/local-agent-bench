import csv, io
from checks import read

SURPLUS, CAR = 1400, 2000


def valid(text):
    if text is None:
        return False, "plan.csv missing"
    rows = [r for r in csv.reader(io.StringIO(text)) if any(c.strip() for c in r)]
    if [c.strip() for c in rows[0]] != ["month", "to_emergency", "to_car"]:
        return False, f"header {rows[0]}"
    months = [f"2027-0{i}" for i in range(1, 7)]
    if [r[0].strip() for r in rows[1:]] != months:
        return False, "months must be 2027-01 .. 2027-06"
    chk, em, car = 6000.0, 3000.0, 0.0
    for r in rows[1:]:
        try:
            e, c = float(r[1]), float(r[2])
        except (ValueError, IndexError):
            return False, f"bad row {r}"
        if e < 0 or c < 0 or e != int(e) or c != int(c):
            return False, f"amounts must be whole dollars, 0 or more: {r}"
        chk += SURPLUS - e - c
        em += e
        car += c
        if chk < 2000:
            return False, f"checking {chk:.0f} at the end of {r[0]}"
        if r[0].strip() == "2027-03" and car < CAR:
            return False, f"car fund {car:.0f} at the end of March"
    if em < 12000:
        return False, f"emergency fund {em:.0f} at the end of June"
    return True, "plan meets every goal"
def check(ws, fixture):
    return valid(read(ws, "plan.csv"))
