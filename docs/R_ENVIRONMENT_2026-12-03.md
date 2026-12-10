# R / RStudio environment — 3 December 2026

## Software choice and verified installation

The researcher selected the free R/RStudio route after discussion of Stata
licensing, and installed RStudio in `D:/Another/R`. The original course rubric
requires data and reproducible code or do-file; it does not prescribe Stata.
The original proposal and Stata drafts are preserved. This environment change
does not change the approved title, economic question or accounting definitions.

- RStudio file metadata: **2026.11.1+204**, `D:/Another/R/rstudio.exe`.
- R runtime installed separately: **4.6.2**, `D:/Another/R-runtime/R-4.6.2`.
- Installer downloaded from CRAN, MD5 matched the published fingerprint, Windows
  Authenticode status `Valid`. Acquisition metadata: `logs/installers/`.
- R runtime executes successfully through `bin/Rscript.exe`; installer exited 0.
- Current-user R and R64 registry entries point to the installed runtime.
- RStudio graphical-session interaction has not been tested; the actual R runtime,
  package loading and scripted computations have been tested.

## Packages and replication

Project add-on packages live in `.R-library/4.6/`, separate from other projects.
`renv.lock` records R version, package versions and repositories. The bootstrap
package and summclust were obtained from the package author's compiled R-universe
repository because CRAN did not provide that bootstrap binary for this R version.

Installed primary packages: `fixest`, `fwildclusterboot`, `data.table`, `jsonlite`,
`ggplot2`, `renv`. `code/R/package_versions.csv` records exact installed versions.

Open `CASA_Phase2.Rproj` in RStudio. `.Rprofile` selects the project package library.
In the RStudio Console, run:

```r
source("code/R/01_validate_pilot.R")
```

This audits existing research observations; it does not estimate models.

For a fresh installation, open the same project and run:

```r
source("code/R/00_setup_environment.R")
```

That installs the current declared packages. For exact replication of this run,
install `renv`, then use `renv::restore(library = .libPaths()[1], prompt = FALSE)`
against the committed lockfile. Do not update the lockfile merely to hide a failed
restoration; record any unavailable version.

## Executed checks

1. `code/R/01_validate_pilot.R`: exit 0 and completion marker. Independent R checks
   passed for 28 transcribed values / four genuine bank-quarters / two banks,
   bank-quarter uniqueness, balance inequalities, missing-rate preservation,
   VPB deposit-category sums and adjacent YTD subtraction. Expense scope remains
   unknown. Output: `outputs/R_pilot_validation_v1.json`.
2. `qa/test_R_econometrics.R`: exit 0 and completion marker. Synthetic fixture
   under `qa/fixtures/` only; no generated rows in research data. Two-way FE
   coefficient agrees with explicit-dummy OLS to <1e-9. Cluster SE agrees with an
   independent `sandwich::vcovCL` calculation under explicitly matched unadjusted
   settings. Webb bootstrap runs and repeats exactly with both seeds set.
   This 199-repetition smoke test is not an empirical finding or a selected
   inference specification. Output: `qa/results/R_econometrics_smoke_v1.json`.

The bootstrap test uses explicit bank and quarter indicators in an `lm` model so
both FE sets are present. It does not assume the bootstrap backend automatically
handles every absorbed-FE configuration.

Date-stamped logs and process return codes are retained in `logs/`. UTC log dates
can be 2 December while local Bangkok time is already 3 December.

## Research still incomplete

No full empirical panel, final models or report Results exist. R availability
removes the Stata licensing barrier, not the missing-data and expense-definition
barriers. Continue official source acquisition and accounting checks before
scaling the pilot. FiinPro access remains scheduled for 5 December via UltraViewer.

Official references:
- https://cran.r-project.org/bin/windows/base/
- https://lrberge.github.io/fixest/
- https://s3alfisc.github.io/fwildclusterboot/
