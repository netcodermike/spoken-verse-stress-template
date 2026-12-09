"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from core import analyze, render

ROOT = Path(__file__).resolve().parent


def invoke(path, *options):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json", *options], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

assert report["expected"] == "u/u/u/" and report["matching_lines"] == 1
assert report["lines"][0]["deviations"] == []
assert [(row["syllable"], row["kind"]) for row in report["lines"][1]["deviations"]] == [(1, "stress"), (2, "stress"), (3, "stress")]
assert report["lines"][2]["deviations"] == [
    {"syllable": 7, "foot": None, "kind": "extra", "expected": None, "actual": "u"}
]
one = {"meter": "/uu", "feet": 2, "lines": [{"text": "one", "stress": "/uu /u"}]}
assert analyze(one)["lines"][0]["deviations"] == [
    {"syllable": 6, "foot": 2, "kind": "missing", "expected": "u", "actual": None}
]
aligned_sample = invoke("sample.json", "--align")
assert aligned_sample.returncode == 0, aligned_sample.stderr
assert json.loads(aligned_sample.stdout)["alignment"] == "minimum edits"
gap = {"meter": "u/", "feet": 3, "lines": [{"text": "word " * 14 + "end", "stress": "u/u//"}]}
assert len(analyze(gap)["lines"][0]["deviations"]) == 2
aligned_gap = analyze(gap, align=True)
assert aligned_gap["lines"][0]["deviations"] == [
    {"syllable": 5, "foot": 3, "kind": "missing", "expected": "u", "actual": None, "observed_syllable": None}
]
assert "missing slot 5" in render(aligned_gap)
assert render(aligned_gap).splitlines()[-2].endswith("...")
added = analyze(dict(gap, lines=[{"text": "extra", "stress": "u//u/u/"}]), align=True)["lines"][0]["deviations"]
assert len(added) == 1 and added[0]["kind"] == "extra" and added[0]["observed_syllable"] == 2
rejects(dict(one, meter="x"))
rejects(dict(one, lines=[{"text": "one", "stress": "u?"}]))

print("Synthetic sample and edge cases passed.")
