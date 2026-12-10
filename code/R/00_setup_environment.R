# Run from the CASA repository root using Rscript --vanilla.
# All add-on packages are installed into this project's private library.
stopifnot(file.exists("CASA_Phase2.Rproj"))
if (file.exists("renv.lock")) stop("Pinned lockfile exists: run code/R/00_restore_environment.R instead of re-snapshotting")
root <- normalizePath(".", winslash = "/", mustWork = TRUE)
r_minor <- strsplit(R.version$minor, ".", fixed = TRUE)[[1]][1]
library_path <- file.path(root, ".R-library", paste(R.version$major, r_minor, sep = "."))
dir.create(library_path, recursive = TRUE, showWarnings = FALSE)
.libPaths(c(library_path, .libPaths()))
options(repos = c(CRAN = "https://cloud.r-project.org"), timeout = 300)
recommended <- c("KernSmooth", "MASS", "Matrix", "boot", "class", "cluster", "codetools",
                 "foreign", "lattice", "mgcv", "nlme", "nnet", "rpart", "spatial", "survival")
packages <- c(recommended, "data.table", "jsonlite", "fixest", "ggplot2", "renv", "fwildclusterboot")
for (package in packages) {
  if (!requireNamespace(package, quietly = TRUE)) {
    cat("Installing", package, "\n")
    install.packages(package, lib = library_path, type = "binary")
  }
  if (package == "fwildclusterboot" && !requireNamespace(package, quietly = TRUE)) {
    # Author-maintained compiled distribution, documented by the package author.
    install.packages(package, lib = library_path, type = "binary",
                     repos = c(author = "https://s3alfisc.r-universe.dev",
                               CRAN = "https://cloud.r-project.org"))
  }
  if (!requireNamespace(package, quietly = TRUE)) {
    stop("Package installation failed: ", package)
  }
}
dir.create("logs", showWarnings = FALSE)
stamp <- format(Sys.time(), "%Y%m%dT%H%M%SZ", tz = "UTC")
writeLines(capture.output(sessionInfo()), file.path("logs", paste0("R_setup_session_", stamp, ".txt")))
manifest <- data.frame(package = packages,
                       version = vapply(packages, function(x) as.character(packageVersion(x)), character(1)))
write.csv(manifest, "code/R/package_versions.csv", row.names = FALSE)
renv::snapshot(project = root, library = c(library_path, .Library), lockfile = "renv.lock",
               type = "all", prompt = FALSE)
cat("CASA_R_ENVIRONMENT_READY\n")
