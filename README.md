# GearMetrics

GearMetrics studies how cameras retain value. It separates used dealer quotes,
reported sales and historical estimates, adjusts launch prices with US CPI,
and tests price models on held-out bodies and product lines.

Version 0.9.0 packages the December 2026 camera study. Nine offline studies
produce the same 35 CSV files as v0.8. The analysis has no third-party
runtime dependencies. Python 3.12 is the tested interpreter.

[Related work and benchmark audit (Chinese, English abstract)](docs/related-work.md)

See [daily price collection](docs/collection.md) for the live pilot and optional Linux timer.

## Start here

From the unpacked repository, run the following in a Python 3.12 environment.

```sh
python -m pip install .
gearmetrics --version
gearmetrics validate
gearmetrics run
python -m unittest discover -v
```

With uv, use `uv sync --locked` and prefix commands with `uv run`.
For a source checkout without installing anything, set `PYTHONPATH=src`
and run `python -m gearmetrics run` from the repository root.

Results land in `results/` under the workspace, which defaults to the
current directory. The bundled snapshot is used unless the workspace has
its own `data/`. Use a dedicated workspace to avoid unrelated CSV files.
Running a study replaces that study's result files. The input files remain
unchanged. Each CSV is written by temporary file and replacement.

## Commands

| Command | Purpose |
| --- | --- |
| `gearmetrics --workspace runs/demo init` | Copy 14 input tables. Refuse an existing data directory. |
| `gearmetrics --workspace runs/demo validate` | Check structure, numeric values, dates and key relationships. |
| `gearmetrics --workspace runs/demo run panel` | Build price panels and compare channels. |
| `gearmetrics run design` | Rank candidate designs and reproduce validation scores. |
| `gearmetrics run --help` | List the available studies. |

Place the global workspace argument before the command. Run all studies
with `run` or select one of the following.

| Study | Useful output |
| --- | --- |
| depreciation | results.csv, models.csv |
| features | features.csv, residuals.csv |
| robustness | robustness.csv |
| video | video_scores.csv |
| substitution | substitution.csv |
| media | storage_scores.csv |
| crossbrand | coverage.csv, cross_scores.csv |
| design | design_pairs.csv, r6ii_check.csv |
| panel | observed_panel.csv, channel_gaps.csv |

## Replay a collection safely

The fixture is synthetic test input. Keep it in a separate demo workspace.

```sh
gearmetrics --workspace runs/demo init
gearmetrics --workspace runs/demo collect --html-dir tests/fixtures --model "Canon EOS R6 Mark II" --as-of 2026-12-13
```

Without `--write`, collection only previews new rows. To persist a replay,
append `--write` to the second command, then run the panel study in that
workspace. Repeating the same observation has no effect. A conflicting
price for the same body and date aborts the batch. A partial fetch never
commits. A lock protects local writers. If a process is killed while writing,
confirm that no writer is active before removing a stale data/.collect.lock.

The optional live Hub adapter accepts `collect --live --model "Canon EOS R6 Mark II"`.
It checks robots rules, enforces a minimum delay and rejects redirects. Only
use it where authorized. The live path requires stable server-rendered HTML
and was exercised in a live pilot. Live collection is off by default. MPB, CPI and
eBay observations remain frozen inputs. The fixture and live parser consume
English pages. A yearless date is interpreted relative to UTC or the supplied
replay date. Recheck the source if page structure or currency changes.

## Research limits

The 49-body extended sample includes five individual quotes and four DSLR
bodies. Historical changes derived from rounded percentages are separate
from direct observations. Samples differ in condition, age and coverage.
Neither the design rankings nor the held-out estimates establish causal
effects. Retention calculations use a November 2026 US CPI proxy. Consult
[research notes](docs/research-v0.8.md) for methods and sources. Those
archived notes refer to the former script names. The CLI above supersedes
the old run instructions.

## Offline diagnostics

Run `gearmetrics --workspace runs/check diagnose` after installation, or
`PYTHONPATH=src python -m gearmetrics --workspace runs/check diagnose`
from a checkout. No network requests are made. This command writes three
CSVs under the workspace's `results/` and leaves the original 35-file
`run` benchmark intact.

- `panel_coverage.csv` counts direct Hub snapshots and optional local updates.
  Adjacent trailing windows are disjoint if the gap is at least the later
  window length, assuming each ends on its publication date. In the frozen
  sample, 38 observations cover 27 bodies. All 11 repeat pairs overlap.
  Inferred prices are excluded. These data cannot validate monthly forecasts.
- `design_vif.csv` projects each centered, normalized predictor on the
  others. Constant and dependent columns are flagged separately. This is a
  linear design diagnostic, not an uncertainty estimate for the age curve.
  In the extended sample the highest VIF is 2.74 for wide.
- `line_comparison.csv` reuses the leave-one-product-line-out predictions.
  Body MAE weights each camera equally. Line MAE averages absolute errors
  within each line before averaging across lines. Negative deltas improve on
  the baseline. Both metrics measure retention in percentage points.

| Extended sample, 49 bodies | Body MAE | Line MAE | Lines improved out of 25 |
| --- | ---: | ---: | ---: |
| Baseline | 5.55 | 5.95 | — |
| Dual CFexpress | 5.68 | 6.23 | 12 |
| Wide 4K120 | 4.82 | 4.72 | 18 |
| Both | 5.03 | 5.07 | 16 |

The baseline uses age, real launch price, replacement status, brand and
DSLR status. The wide flag captures 4K120 at up to 1.1× crop. Its line MAE
gain shrinks to 0.50 points in the 40-body mirrorless grade-pick sample.
These are exploratory comparisons on dealer quotes. No causal premium or
future transaction price follows from the scores.

## Video sensitivity analysis

From the repository root, run `PYTHONPATH=src python -m gearmetrics --workspace runs/check stability`.
This offline analysis uses the frozen design cohorts, not live price updates.
It writes `results/wide_stability.csv` and `results/heldout_residuals.csv` inside the workspace.

Each comparison holds out an entire product line. Negative deltas favor the added
terms. The original two-stage fit is included for comparison. Ridge models fit
log retention with an unpenalized intercept and training-fold standardized
predictors. The objective is summed squared error plus 1 or 10 times the squared
coefficient norm. Predicted percentages use direct exponentiation without
clipping. Age enters as years (exp), log(1 + years) (power), or years with
a slope change at five years (hinge). These are sensitivity checks on the
same data, not independent model selection and testing.

| Added wide flag, exponential ridge with penalty 1 | 49 bodies, delta pp | 40 mirrorless grade picks, delta pp |
| --- | ---: | ---: |
| Standard controls | −0.74 | −0.12 |
| Plus January 2020 or later launch | −0.23 | +0.14 |
| Plus dual CFexpress | −0.98 | −0.04 |
| Plus both | −0.33 | +0.07 |

The January 2020 cutoff is exploratory. With one valuation period it is
a step in age. It cannot isolate sensor or processor generations. The final
contrast adds Canon and Nikon interactions with wide to both controls and
the wide main effect. There are no wide Panasonic observations in these
cohorts. Residuals use the model before interactions. Positive gaps mean
the observed asking price retained more value than predicted.

The intervals are the central 95% of 5,000 paired resamples of equally
weighted line MAE differences (seed 20261213). Predictions stay fixed.
These intervals describe sensitivity to line composition. They omit refit
uncertainty, dependence across overlapping training sets and multiple-testing
adjustments. No causal premium can be inferred.

## Daily panel

[Daily camera panel](https://github.com/YuMi-coding/GearMetrics/actions/workflows/daily.yml) runs at 06:17 America/Chicago.
It checks replay and rate limiting, validates saved observations and rebuilds
the panel on a temporary runner. Pushes changing the workflow run only this audit.
The audit reports the observation count before any live refresh.

The [source terms](https://usedcamerahub.com/terms) ask data users to contact
the operator. Leave the repository Actions variable `HUB_PUBLIC_COLLECTION`
unset until daily requests for 26 models and public redistribution of the
aggregates are approved. Set it to `approved` to enable scheduled or manual
collection on main. Remove it to pause future live runs. Avoid running a
second timer against the same source.

The live job restores `observations/updates.csv` into a fresh workspace.
It pushes only this file to main after a complete successful refresh with
new observations. Any failed model blocks publication for the whole batch.
Check the Actions log for errors. After resolving them, use Run workflow on main.
The frozen study inputs remain unchanged.

## Development

- `src/gearmetrics/analysis/` contains the nine research modules.
- `repository.py` isolates workspaces and CSV I/O. `validation.py` checks inputs.
- `collectors/` separates the Hub parser, replay and live transports, and commit logic.
- `tests/v08.json` pins SHA-256 values from the original release.
- CI builds a wheel and runs offline tests on pushes, pull requests and manual dispatch.

See [CONTRIBUTING.md](CONTRIBUTING.md) for changes to metrics or data.
No project license has been selected. Third-party source terms apply to the
underlying observations. Review redistribution rights before publication.
