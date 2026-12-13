# Payload Contract Diff

Detect changes in JSON response structure without logging payload values.

Python 3.10+ · MIT · Local processing · No runtime dependencies

## Interactive preview

Download and extract the repository, then run `python ui.py` from its root.
Open the printed loopback URL if your browser does not launch. The example runs immediately. Paste text or select two UTF-8 files up to 5 MB each, choose **Compare**, and download the JSON report. **Load example** restores the sample. Stop with Ctrl+C.

The viewer uses temporary files on your machine and the same Python comparison engine as the CLI. Use the CLI for automation. The viewer runs from source and is not installed by pip.

## Catch an API change before a mapping fails

A supplier starts returning quantity as a string. Order IDs and SKUs change on every request, so comparing raw responses would bury the useful signal.

```sh
python -m pip install .
payload-diff examples/before.json examples/after.json --fail-on risk
```

Expected exit **1**. [Full JSON output](examples/diff.json)

| Path | Observation |
| --- | --- |
| `$["currency"]` | Removed |
| `$["lines"][*]["qty"]` | Number became string |
| `$["status"]` | Added |

## Use in CI

Compare a representative baseline with a fresh response from the same scenario. Redirect stdout to a JSON file. With `--fail-on any` (default), any change exits 1. Use `risk` to allow additions or `never` to report only. Successful checks exit 0. Invalid input, duplicate keys and unreadable files exit 2.

## What the report means

Each path collects all observed JSON types. Arrays pool their elements regardless of order or length. Null is distinct from a missing key. Integers and decimals both count as numbers. Field names are JSON-quoted to distinguish literal dots and brackets from nesting.

This compares samples, not a formal schema. Empty arrays can hide child paths, optional fields may appear removed, and a field present on just one array element is still observed. Review these findings before changing a mapping. Values, formats and per-element required fields are not checked. Files must fit in memory.

The tool runs offline. Reports include field names, which can contain sensitive identifiers in dynamic maps. Keep private reports out of version control.

[Contributing and tests](CONTRIBUTING.md) · [MIT](LICENSE)
