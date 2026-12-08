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

## Input and interpretation

Provide one repeating `meter`, the requested number of `feet`, and a list of `lines` with
`text` and `stress`. Mark each unstressed syllable with `u` and each stressed syllable with
`/`. Spaces between notes or feet are optional. The line text is a label for your manually
supplied scan.

The checker compares annotation slots in order and reports stress changes, missing marks, and extra
marks with one-based syllable positions. Reread positions after an omitted middle syllable because the
tool aligns marks by position. The JSON report includes the expected and recorded marks for each change.
