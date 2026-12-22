def make_report(rows):
    """rows: list of dicts with name, dept, hours, rate. Returns the report text."""
    lines = []
    lines.append("PAYROLL REPORT")
    lines.append("=" * 14)
    total = 0.0
    by_dept = {}
    for r in sorted(rows, key=lambda r: (r["dept"], r["name"])):
        hours = r["hours"]
        rate = r["rate"]
        if hours > 40:
            pay = 40 * rate + (hours - 40) * rate * 1.5
        else:
            pay = hours * rate
        pay = round(pay, 2)
        total += pay
        by_dept[r["dept"]] = round(by_dept.get(r["dept"], 0.0) + pay, 2)
        lines.append(f"{r['name']:<10} {r['dept']:<6} {hours:>5.1f}h {pay:>9.2f}")
    lines.append("-" * 34)
    for dept in sorted(by_dept):
        lines.append(f"{dept:<17} {by_dept[dept]:>16.2f}")
    lines.append(f"{'TOTAL':<17} {round(total, 2):>16.2f}")
    if not rows:
        lines.append("(no rows)")
    return "\n".join(lines)
