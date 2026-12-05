# Contributing

Thanks for improving `research-data-figures`.

## Development setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
export PYTHONPATH="$PWD/scripts${PYTHONPATH:+:$PYTHONPATH}"
python -m pytest -q
python scripts/audit_release.py
```

## Changes we welcome

- data-preparation checks with clear input/output contracts;
- general chart recipes backed by a real data relationship;
- accessibility, typography and export fixes;
- tests for parsing, duplicate keys, missingness and row provenance;
- documentation and reproducible DEMO examples.

Please avoid adding project-specific paths, private datasets or universal scientific thresholds without evidence. New chart examples must use synthetic data, remain labelled DEMO and include source data.

## Pull requests

1. Describe the scientific question and the data shape.
2. Keep data preparation, computation and plotting separable.
3. Add or update tests for behavior changes.
4. Run the test suite and release audit.
5. Update `SKILL.md` or the relevant reference when the workflow changes.
6. Do not commit generated personal QC output, credentials or raw study data.

By contributing, you agree that your contribution may be distributed under the MIT License.
