# Camera depreciation

How much of a camera's original buying power survives in the US used market?
This pilot covers 22 Sony full-frame Alpha E-mount generations in the A7, A7R,
A7S, A7C, A7CR, A9 and A1 lines. It excludes minor display refreshes (IIIA,
IVA), cinema and ZV bodies. The snapshot was retrieved on 2026-12-12.

## Reproduce offline

Run these commands from the extracted project directory with Python 3.10+
and the standard library. No credentials or network access are needed.

    python analyze.py
    python -m unittest -v

The script overwrites results.csv, models.csv and sensitivity.csv.
The tests pin this first release. Update the snapshot assertions when adding data.

## Data and interpretation

* data/cameras.csv contains announcement month, approximate US body-only launch
  MSRP in dollars, effective megapixels, stabilization, dual slots, sensor stacking
  and global shutter. Binary fields use 1 for yes. Source links identify a
  reference for each model. Prices are rounded estimates and sources can differ
  by a dollar or two. Hardware flags are preliminary manual annotations and do
  not enter the fits.
* data/prices.csv contains MPB US asking prices. The main sample uses the
  Excellent price in “Our top picks by condition”. This is a retailer selection,
  not a median, sale price or trade-in offer. Stock counts span all grades.
  A7 has an individual listing and A7R VI only a Like new quote in this snapshot.
  Both remain visible but are excluded from fitting. Pages may be cached at
  different dates. The retrieval date is not a guaranteed listing date.
* data/cpi.csv contains BLS CPI-U, US city average, all items, unadjusted
  (1982–84 = 100). October 2025 is missing in the source and left out.
  The latest available month through retrieval is November 2026.
* To add another snapshot, append one row per model with a new retrieval date
  and extend the CPI table. The script uses only the latest batch. Archive
  outputs separately to keep earlier results.

## Methods

Age t is the number of months from announcement to the CPI base month divided
by 12. The December asking prices use November as a proxy. For results.csv,
adjusted = MSRP × base CPI / announcement CPI, nominal = ask / MSRP,
real = ask / adjusted, annual_loss = 1 − real^(1/t). Rates are fractions.
Annualizing less than one year can magnify short-term changes.

Each candidate has one parameter k fitted by least squares on retention levels
over [0, 3]. Linear uses 1 − kt, exponential uses exp(−kt), and power uses
(1 + t)^(−k). All start at 100%. models.csv reports full-sample k and
leave-one-model-out errors in percentage points. Each held-out prediction
uses a fresh fit on the remaining models. sensitivity.csv omits bodies under
24 months. Avoid extrapolating the linear fit beyond the observed range.

| Curve | Mean absolute error (pp) | Root mean square error (pp) |
| --- | ---: | ---: |
| Exponential | 5.65 | 6.83 |
| Linear | 8.04 | 9.65 |
| Power | 12.66 | 14.27 |

The exponential fit implies about 12.4% real depreciation per year across
these generations. Removing the newest eligible body changes k from 0.1320
to 0.1317. Models released in different years also differ in design, successor
availability and supply. This single cross-section cannot identify feature
effects or validate forward forecasts. The same folds were used to rank
curves, so the top score is exploratory. Future work should collect repeated
SKU-level quotes with condition, shutter count, and contemporaneous new prices.

## Feature study (v0.2)

Run after the baseline, with the same interpreter:

    python features.py
    python robustness.py
    python -m unittest -v

Each fold first fits exponential retention on the training set. An ordinary
least squares regression then predicts the training residuals in percentage
points with an intercept, optionally log(real MSRP / 4000), and one candidate
at a time. This is a two-stage predictor. It holds the first-stage age curve
fixed during the second stage. The reference includes the intercept, which
explains the small MAE difference from models.csv. Positive improvement means
lower mean absolute error. The coefficient uses all eligible bodies. The
leave-one-out slope range is a sensitivity check, not a confidence interval.

* residuals.csv has held-out age predictions, observed retention in percent,
  gaps in percentage points and feature values. Price is the log ratio above.
* features.csv reports estimates and validation errors. predictions.csv keeps
  each held-out prediction. mp_double measures log2(MP/24), high_mp starts at
  40 MP, compact includes A7C/II and A7CR, full_stack excludes partial stacking.
  Dual and IBIS are binary. Successors counts later announcements in the same
  catalog family, including bodies without comparable prices. Replaced indicates
  at least one successor. A7CR is its own lineage.
* robustness.csv holds out either one body or an entire product series.
  A7C and A7CR share a validation group to limit leakage. MAE weights each
  camera equally. Each subset excludes observations from training and evaluation
  but preserves the known genealogy.

With real launch price included, adding successor status reduces held-out MAE
from 5.37 to 4.27 pp. Holding out complete series reduces the gain to 0.78 pp.
Excluding compact bodies leaves only 0.05 pp of that gain. All six current
models in this sample are younger than 6.4 years. Five bodies lie in
the shared age interval of the two groups (49–76 months). The coefficient
cannot establish a price drop on release day. That requires prices before
and after each announcement, with comparable untreated models and controls
for changes in new-body prices. No candidate was tested on a separate market.

## Video and substitution test (v0.3)

Run `python video.py` and `python -m unittest -v`. No third-party packages
are needed. Inputs and results use the same 2026-12-12 collection date and
November CPI proxy as v0.2.

The analysis uses 20 eligible bodies. data/video120.csv is a positive list
for this frozen sample plus two comparison bodies. Review the list before
adding models. Unlisted eligible bodies are coded as lacking 4K120. Fast
means UHD 120p (including 119.88p). Wide means approximately 1.1x crop or
less in that mode. Crop classes use rounded manufacturer descriptions,
including 10% crop as the same class as 1.1x. Additional stabilization
crops are ignored. A7 V uses Super 35. Only A1, A1 II, A9 III and A7S III
meet the wide criterion within the fitted sample.

video.py fits the training-only exponential age curve, then regresses its
training residuals on an intercept and each indicated combination of log
real MSRP, successor status, and video flags by Gram-Schmidt orthogonalization.
video_predictions.csv gives held-out cases. video_scores.csv summarizes
errors in percentage points for leave-one-body-out, leave-one-series-out,
and leave-one-body-out excluding A7S III. These are exploratory comparisons
chosen after noticing the A7S III residual.

| Body holdout model after age | MAE | RMSE |
| --- | ---: | ---: |
| Price | 5.37 | 6.62 |
| Price + wide | 4.72 | 5.24 |
| Price + replaced | 4.27 | 5.88 |
| Price + replaced + wide | 4.67 | 5.46 |

Adding wide to the successor model helps 10 bodies and hurts 10. It reduces
large errors enough to improve RMSE while increasing MAE. For A7S III the
prediction rises from 45.51% to 49.38%, against 58.81% observed. Neither
difference identifies the dollar value of a specific hardware component.

### External comparison

data/market.csv records MPB US and Sony USA advertised body prices from
non-synchronized pages, potentially cached. A7S III uses the original
Excellent pick for comparability. Sony's promotional price is used where
visible. FX3 has only a mixed-grade range and is excluded from ratios and
model tests. The ZV-E1 needs a free license for 4K120. See the
[Sony upgrade information](https://www.sony.com/electronics/support/e-mount-body-zv-e-series/zv-e1)
and model links in the CSV. Both comparison rows in market_results.csv
assume no direct successor at the base date.

Market percentages obey real retention = new / adjusted launch price
times used / new. This decomposition does not by itself establish pricing
causality. The ZV-E1 is a deliberately selected external case, never in the
training sample. Its observed 74.67% lies between the price + successor
prediction (70.38%) and the same model with wide (79.42%). Both bodies
qualify for wide video, yet ZV-E1 has one SD slot and no built-in finder.
Prices indicate a trade-off between bundles. A reliable substitution index
would require more matched alternatives, regional availability and price
histories. Current new prices are descriptive only and are not predictors.

## Substitution and recording media (v0.4)

Run `python substitution.py` and `python -m unittest -v`. substitution.csv
enumerates eligible targets and alternatives from six observed Sony full-frame
E-mount models with IBIS, 4K120 10-bit 4:2:2 and Excellent US quotes. The
ZV-E1 needs its free upgrade. The mixed-grade FX3 and unmatched A7R VI are
excluded. This is a conditional comparison of asking prices on 2026-12-12,
not an exhaustive market minimum or an estimated resale effect.

All scenarios use XAVC S 4K 280 Mbps without proxies. Wide permits approximate
crop up to 1.1x. Super35 permits up to 1.5x. One requires one SD card and
no finder. Two requires a finder and two usable SD slots. Two_cfa requires
a finder and two Type A cards. Mixed requires a finder and one of each card.
Two-card costs provision both slots. They do not guarantee simultaneous
recording under arbitrary proxy, codec or slow-motion settings.

For each target and profile, enumerate compatible slot assignments, exclude
the target, then sort by body ask plus new cards needed after crediting
compatible cards already owned. Two inventory scenarios are included.
Count alternatives under fixed budgets, report the lowest price, its difference
and its ratio to the target kit. No match means zero choices and undefined
minimum. Compare identical card loads within each profile. Card prices then
cancel in dollar differences but can change budget feasibility. Prices in
data/cards.csv are illustrative B&H snapshots, not matched capacity or
lowest market prices. Replace them with local quotes for sensitivity tests.
No taxes, readers, lenses, trade-in fees or resale credits are assumed.

data/slots.csv separates UHS-II and Type A support by slot. data/buffer.csv
has an independent Sony A1 benchmark for context only. Its SD capacities
differ from the shopping examples. Buffer clear time depends on workload,
firmware and card. No missing throughput is imputed from a bus rating.
No current-price ratio or target-price budget count should enter a model of
the same target price. For prediction use independently dated competitor
prices, predefined budgets and a time-based test split.

## Storage study (v0.5)

Run `python storage.py` and `python -m unittest -v`. The script uses the
same 20 Alpha bodies as v0.3. data/slots.csv covers the full 22-body catalog
and ZV-E1. Legacy_SD denotes a single older SD slot without documented
UHS-II support. No sustained rate is inferred. Empty codec guides mean the
body is outside the curated v0.4 substitution comparison. That comparison
still returns the same six candidate bodies.

storage_features.csv contains the flags for one or more UHS-II slots,
two UHS-II slots, any Type A slot, dual Type A, and the Type A slot count.
storage_scores.csv compares each variable separately against the same age,
real launch price and successor reference. storage_predictions.csv reports
held-out errors. Dollar costs stay in the user scenarios to avoid assigning
the same card purchase to every buyer.

| Added variable | Body MAE (pp) | Series MAE (pp) |
| --- | ---: | ---: |
| None | 4.274 | 4.480 |
| Any UHS-II | 4.220 | 4.413 |
| Any Type A | 4.339 | 4.342 |
| Dual Type A | 4.423 | 4.649 |
| Type A slot count | 4.269 | 4.443 |

Dual Type A and low-crop 4K120 agree for 19 of the 20 fitted models.
Only A7R V distinguishes them. A holdout that removes this body makes
the joint design rank deficient. No independent premium is identifiable
with confidence. More observations across different feature bundles matter
more than trying additional transformations of these two predictors.

data/buffer.csv has 18 source-linked card tests across four bodies.
Compare only within the same body and mode. The A7 V tests use compressed
RAW plus JPEG at three drive speeds. Other bodies use uncompressed RAW
plus JPEG and differ in file size and frame rate. Censored values like
300+ and <1 are kept verbatim. The tests use different card capacities,
so the comparisons are between specific products, not isolated effects of
a bus. No transfer rate is derived from buffer depth divided by clear time.
The A7S III guide describes borrowed A1 and A7 IV measurements, which were
excluded. These benchmarks are descriptive and never used as regressors.

## Cross-brand study (v0.6)

Run `python crossbrand.py` and `python -m unittest -v` from this directory.
The v0.2–v0.5 scripts retain the Sony-only cohort. data/expansion.csv adds
15 US full-frame bodies with links to prices and specifications. The main
analysis adds six Canon and six Nikon MPB Excellent grade picks to the
20 Alpha observations. The extended check also uses individual Excellent
listings for EOS R5, Z8 and Z9. Web snapshots retrieved December 12, 2026
can differ in age by several weeks. SKU samples are a sensitivity check.
Launch prices are approximate USD. The CPI proxy remains November 2026.

Definitions and choices:
* Dual CF means two CFexpress-capable slots, either A or B. A combo slot
  counts once. B+SD counts as zero for this indicator. This distinction
  does not imply identical bus speeds, card costs or write performance.
* Wide means at least one internal 4K 100/120p mode using approximately
  full sensor width (up to about 1.1x crop). DCI, UHD and slow-motion
  recording qualify. Sound, codecs, heat and recording duration can differ.
  Z6 III uses a crop and does not qualify. This screen is less restrictive
  than the Sony substitution study. Empty video links indicate bodies
  coded without 4K120, based on general specifications.
* Replaced is a manual same-line successor flag through November 2026.
  R6, R6 II, R8, R5, Z6 II and Z5 are coded replaced. See the
  [R8 II announcement](https://www.usa.canon.com/newsroom/2026/20260915-consumer).
  No successor is inferred solely from another model's similar price.
  The cohort is selective, not a census. R3 and R1 are separate lines.
* cross_sample.csv holds log real price relative to USD 4000 and percentage
  retention. coverage.csv reports binary phi and pair VIF. Auxiliary VIFs
  regress each feature on the other plus linear age, log real price,
  successor status and applicable brand indicators. These diagnose the
  design, not coefficient uncertainty for the two-stage fit.
* cross_scores.csv and cross_predictions.csv use training-only exponential
  age fits plus OLS residual adjustments for log real MSRP, successor
  status, brand indicators (Sony reference) and optional features. Hold
  out either one body or its entire product line. Rank failures invalidate
  a score. cross_sensitivity.csv repeats the fits after specified omissions.

| Series holdout MAE (pp) | Base | Dual CF | Wide | Both |
| --- | ---: | ---: | ---: | ---: |
| Main (32) | 4.372 | 4.316 | 4.559 | 4.586 |
| Extended (35) | 5.108 | 5.048 | 4.855 | 4.975 |

These cohorts have different mixes of models and quote sources. Compare
specifications within rows. Removing A7R V leaves only a 0.003 pp gain for
dual CF in the main cohort. All three main wide-only observations are Canon,
and the only dual-only observation is Sony. The main analysis contains no
dual Type B body. Additional independent designs and repeated prices are
needed before attributing price differences to the slots themselves.

## v0.7 • Targeted sampling and cross-generation checks

Run `python design.py` then `python -m unittest -v` using Python 3.10+
from this directory. The prior studies are frozen. data/candidates.csv adds
16 designs from a US MPB snapshot retrieved on December 12, 2026. Twelve
have Excellent grade picks, two have individual Excellent listings and two
have no comparable quote. No missing price was imputed.

### Design criterion

The two target columns T are dual CFexpress and low-crop 4K120. Project T
off an intercept, linear age, log CPI-adjusted launch price, successor status,
brand indicators and a DSLR flag. For the residual matrix Z, use det(Z'Z)
as the D-s criterion. This targets a two-coefficient linear design proxy,
not the complete two-stage price estimator. The first member of a new
brand or architecture cannot identify a contrast within that category.
We exhaustively rank 16 singles and 120 pairs against the 32-body v0.6
cohort. This is retrospective. Quotes were collected in the same session,
but the ranking uses no observed resale prices. design_single.csv and
design_pairs.csv show relative determinants and the implied two-parameter
ellipse area reduction 100 × (1 − 1 / sqrt(ratio)) under fixed, independent,
equal-variance errors. This is not a measured forecast improvement.
design_next.csv ranks remaining candidates after the 44-body cohort.

### Observation rules

* S1R and S1H use detailed launch/pricing months, February and August 2019.
  S5 II and IIX are one validation family. R5 C is held with R5.
  The R and RP are treated as lacking same-name successors. An alternate
  run counts both as superseded. DSLR lines do not count mirrorless
  replacements. This distinction can affect comparisons of older cameras.
* B denotes Type B support including firmware upgrades. CompactFlash is
  distinct from CFexpress. See the [Nikon guide](https://www.nikonusa.com/learn-and-explore/c/products-and-innovation/understanding-and-using-cfexpress-type-b-media-cards)
  and [Canon 1D X III release](https://www.usa.canon.com/newsroom/2020/20200106-1dxmkiii).
  Only the XQD version of D5 is a candidate. D5 and D6 are design-only.
* Source pages change. The samples are not sales or synchronized quotes.
  The 49-body check includes five individual listings from both versions.
  Firmware support is evaluated at the study date, not necessarily at launch.

### Results

See design_coverage.csv, design_scores.csv and design_predictions.csv.
All validation holds out an entire family. Age is fitted on training data
then residuals are adjusted for price, successor, brand, architecture where
applicable and the features under test. Compare errors within each cohort.
The mirrorless group grows to 40 but has only one dual-only body.
Adding four DSLRs creates the second dual-only observation. The clean
mirrorless base MAE is 4.936 pp versus 4.916 with wide and 5.085 with both.
With the alternative successor coding, the base MAE is 4.605 and adding wide
raises it to 4.668 (design_alternative.csv). This reversal argues against a
stable video premium. r6ii_check.csv illustrates cohort dependence. The R6 II
is held out with its family. Dollar estimates are reconstructed reference
values, not transaction forecasts or buying thresholds.

## v0.8 • Dated observations and channel differences

Run `python panel.py` then `python -m unittest -v`. The frozen December 12,
2026 Austin snapshot is in nominal USD. Source UTC updates can be dated
December 13 (02:00 UTC is still December 12 in Austin). No inferred history
is used in earlier model fits. Model names match the v0.7 catalog.

### Three separate measurement processes

1. [CameraPrice.watch methodology](https://cameraprice.watch/method/).
   data/events.csv holds 93 latest counted eBay US item prices for 24 bodies,
   November 25 through December 12. Origin is seller country. Source dates are
   retained as displayed. Row IDs are local. Distinct listings can share
   both date and price. These are up to four recent sales per page and do
   not constitute a complete or random sales history. No standard grade was
   available. Two READ titles are flagged for review. daily_sales.csv has
   72 model-days. daily_screened.csv excludes flagged titles and overseas
   sellers. Missing dates are unknown and must not be filled with zero.
2. data/sold30.csv keeps 16 separately reported eBay US rolling medians with
   at least ten counted sales. Pooled international and 90-day fallbacks
   are excluded. Windows can exceed the tracker’s available history.
   These medians cannot be recomputed from the four recent listings.
   channel_gaps.csv compares 14 matching MPB Excellent grade picks to these
   medians. The matched-model median of ask/sold minus one is 14.60%.
   Condition, channel, warranty, timing and sampling all differ.
3. [Used Camera Hub methodology](https://usedcamerahub.com/methodology).
   data/hub.csv holds 38 published snapshots across 27 bodies. Only 11 have
   two distinct publication dates. Dealers are inferred from disappearance,
   so this combined indicator is not a pure transaction series. Dates use
   the 2026 collection year. Four alternate same-day observations are in
   data/conflicts.csv. Direct page reads take priority over cached snippets.
   observed_panel.csv appends validated refreshes. The Nikon Z5 II is labeled
   OTHER and retained only for audit and exploratory output.

### Trend proxy

trend_panel.csv uses each model's latest frozen observation. Infer day −k
as current / (1 + reported percentage change / 100). The percentages are
rounded, the historical mix and window can change, and dates assume calendar
days. Reported cents reflect arithmetic, not measurement precision. Two of
three points per body are derived. matched_panel.csv restricts to 14 BODY
pages dated December 12 with current 30-day windows. matched_summary.csv
reports equal-weight median changes. This group differs from the 14 channel
matches. Do not use inferred values as independently collected observations.
The time span and selection cannot support causal event studies or a reliable
annual depreciation rate. No inflation adjustment is applied to these short
nominal series. Earlier project outputs still use CPI.

### Append observations

Run `python collect.py --live --model "Canon EOS R6 Mark II"` for a dry run,
or `python collect.py --html-dir snapshots` for saved HTML files named after
the URL slug plus .html. Add --write to append new model/dates to
data/updates.csv, then run `python panel.py` to rebuild observed_panel.csv
and latest_trends.csv. Run only one writer. The frozen tables are unchanged.
Duplicate rows are skipped. Conflicts are printed and rejected. Live mode
checks robots rules, spaces requests and requires server-rendered text.
Parser tests are offline. Live networking was not tested in this build.
Use a local weekly scheduler only if desired and permitted. No task or
automatic publication is enabled. This collector refreshes Hub only.
