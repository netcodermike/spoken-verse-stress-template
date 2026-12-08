"""Compare supplied stress marks with the syllables in a repeating meter template."""

from itertools import zip_longest


def annotation(value, label, limit):
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a string of u and / marks")
    marks = "".join(value.split())
    if len(marks) > limit or any(mark not in "u/" for mark in marks):
        raise ValueError(f"{label} must use only u and / marks, up to {limit}")
    return marks


def analyze(data):
    meter = annotation(data.get("meter"), "meter", 8)
    feet = data.get("feet")
    if not meter or type(feet) is not int or not 1 <= feet <= 12:
        raise ValueError("provide a nonempty meter and an integer feet count from 1 to 12")
    expected = meter * feet
    lines = data.get("lines")
    if not isinstance(lines, list) or not 1 <= len(lines) <= 1000:
        raise ValueError("lines must contain up to 1,000 annotated lines")

    reports = []
    for index, line in enumerate(lines, 1):
        if not isinstance(line, dict):
            raise ValueError("every line must be an object")
        name = line.get("text")
        if not isinstance(name, str) or not name.strip() or not name.isprintable() or len(name) > 240:
            raise ValueError("each line needs printable text of up to 240 characters")
        observed = annotation(line.get("stress"), f"line {index} stress", 120)
        changes = []
        for syllable, (target, actual) in enumerate(zip_longest(expected, observed), 1):
            if target == actual:
                continue
            kind = "extra" if target is None else "missing" if actual is None else "stress"
            changes.append({
                "syllable": syllable, "foot": (syllable - 1) // len(meter) + 1 if target else None,
                "kind": kind, "expected": target, "actual": actual,
            })
        reports.append({"line": index, "text": name, "observed": observed, "deviations": changes})
    return {"meter": meter, "feet": feet, "expected": expected,
            "matching_lines": sum(not row["deviations"] for row in reports), "lines": reports}


def render(report):
    expected = report["expected"]
    lines = [f'Meter {report["meter"]} x {report["feet"]} | u unstressed / stressed',
             "Expected: " + expected, f'{report["matching_lines"]} of {len(report["lines"])} lines match', ""]
    for row in report["lines"][:5]:
        lines.append(f'{row["line"]:>3}  {row["text"][:65]}')
        changes = row["deviations"]
        notes = ", ".join(f'{item["syllable"]} {item["kind"]}' for item in changes[:3])
        if len(changes) > 3:
            notes += f' + {len(changes) - 3} more'
        observed = row["observed"][:36] + ("..." if len(row["observed"]) > 36 else "")
        lines.append(f'     {observed or "(no marks)"}   {notes or "matches"}')
    if len(report["lines"]) > 5:
        lines.append(f'... {len(report["lines"]) - 5} more lines in --json.')
    return "\n".join(lines)
