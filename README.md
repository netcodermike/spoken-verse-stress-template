# Spoken Verse Stress Template

Compare manually annotated stresses in synthetic lines with a chosen repeating meter.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

Use `python app.py sample.json --align` for a minimum-edit alignment. It identifies a missing or
extra mark inside a line without cascading positional differences through the rest of the line.

## Input and interpretation

Provide one repeating `meter`, the requested number of `feet`, and a list of `lines` with
`text` and `stress`. Mark each unstressed syllable with `u` and each stressed syllable with
`/`. Spaces between notes or feet are optional. The line text is a label for your manually
supplied scan.

The checker compares annotation slots in order and reports stress changes, missing marks, and extra
marks with one-based syllable positions. Reread positions after an omitted middle syllable because the
tool aligns marks by position by default. The JSON report includes the expected and recorded marks
for each change. With `--align`, `syllable` gives the expected slot and `observed_syllable` gives the
position in the supplied scan when there is a recorded mark. An extra mark is anchored before the
next expected slot. Repeated marks can produce several equally good alignments. The checker resolves
ties toward matching or correcting a pair of marks.
