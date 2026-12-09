"""Compare supplied stress marks with the syllables in a repeating meter template."""

from itertools import zip_longest


def annotation(value, label, limit):
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a string of u and / marks")
    marks = "".join(value.split())
    if len(marks) > limit or any(mark not in "u/" for mark in marks):
        raise ValueError(f"{label} must use only u and / marks, up to {limit}")
    return marks


def aligned_slots(expected, observed):
    """Align marks with minimum edits, preferring a diagonal step when costs tie."""
    costs = [list(range(len(observed) + 1))]
    for i, target in enumerate(expected, 1):
        row = [i]
        for j, actual in enumerate(observed, 1):
            row.append(min(costs[i - 1][j - 1] + (target != actual), costs[i - 1][j] + 1, row[j - 1] + 1))
        costs.append(row)

    i, j = len(expected), len(observed)
    slots = []
    while i or j:
        if i and j and costs[i][j] == costs[i - 1][j - 1] + (expected[i - 1] != observed[j - 1]):
            slots.append((i, j, expected[i - 1], observed[j - 1]))
            i -= 1
            j -= 1
        elif i and costs[i][j] == costs[i - 1][j] + 1:
            slots.append((i, None, expected[i - 1], None))
            i -= 1
        else:
            slots.append((i + 1, j, None, observed[j - 1]))
            j -= 1
    return reversed(slots)


def analyze(data, align=False):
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
        slots = (aligned_slots(expected, observed) if align else
                 ((i, i, target, actual) for i, (target, actual) in enumerate(zip_longest(expected, observed), 1)))
        for syllable, observed_syllable, target, actual in slots:
            if target == actual:
                continue
            kind = "extra" if target is None else "missing" if actual is None else "stress"
            change = {
                "syllable": syllable, "foot": (syllable - 1) // len(meter) + 1 if target else None,
                "kind": kind, "expected": target, "actual": actual,
            }
            if align:
                change["observed_syllable"] = observed_syllable
            changes.append(change)
        reports.append({"line": index, "text": name, "observed": observed, "deviations": changes})
    report = {"meter": meter, "feet": feet, "expected": expected,
              "matching_lines": sum(not row["deviations"] for row in reports), "lines": reports}
    if align:
        report["alignment"] = "minimum edits"
    return report


def summarize_change(item):
    if "observed_syllable" not in item:
        return f'{item["syllable"]} {item["kind"]}'
    if item["kind"] == "extra":
        return f'extra observed {item["observed_syllable"]} before slot {item["syllable"]}'
    if item["kind"] == "missing":
        return f'missing slot {item["syllable"]}'
    return f'stress at slot {item["syllable"]} (observed {item["observed_syllable"]})'


def render(report):
    expected = report["expected"]
    lines = [f'Meter {report["meter"]} x {report["feet"]} | u unstressed / stressed',
             "Expected: " + expected, f'{report["matching_lines"]} of {len(report["lines"])} lines match', ""]
    if "alignment" in report:
        lines.extend(("Alignment: minimum edits", ""))
    for row in report["lines"][:5]:
        label = row["text"]
        if len(label) > 65:
            label = label[:62].rstrip() + "..."
        lines.append(f'{row["line"]:>3}  {label}')
        changes = row["deviations"]
        notes = ", ".join(summarize_change(item) for item in changes[:3])
        if len(changes) > 3:
            notes += f' + {len(changes) - 3} more'
        observed = row["observed"][:36] + ("..." if len(row["observed"]) > 36 else "")
        lines.append(f'     {observed or "(no marks)"}   {notes or "matches"}')
    if len(report["lines"]) > 5:
        lines.append(f'... {len(report["lines"]) - 5} more lines in --json.')
    return "\n".join(lines)
