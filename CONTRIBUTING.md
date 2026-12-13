# Contributing

Use Python 3.12 and a fresh virtual environment. Install locally with
`python -m pip install -e .`, then run `python -m unittest discover -v`.
Run `ruff check src tests` for the same static checks as CI.

Keep collection and analysis separate. A new data source should provide
a transport-independent parser, a fixture with no personal data, source
attribution, and failure tests. Keep grades, currencies and observation
windows explicit. Preserve missing prices and distinguish them from zeros.

The frozen regression manifest covers the original v0.8 CSV bytes, including
line endings. Investigate differences before changing an expected digest.
For intentional research changes, version the benchmark separately and
document changes to sample selection and outputs. Do not commit live
workspace data, generated reports, credentials or third-party HTML.
