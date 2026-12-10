# Restore pinned versions without rewriting the lockfile.
source(".Rprofile")
if (getRversion() != "4.6.2") stop("Replication target is R 4.6.2; install that runtime first")
if (!requireNamespace("renv",quietly=TRUE)) install.packages("renv",lib=.libPaths()[1])
before <- unname(tools::md5sum("renv.lock"))
renv::restore(project=getwd(),lockfile="renv.lock",library=.libPaths()[1],prompt=FALSE)
stopifnot(identical(before,unname(tools::md5sum("renv.lock"))))
lock <- jsonlite::read_json("renv.lock",simplifyVector=FALSE)
for (name in names(lock$Packages)) {
  if (!requireNamespace(name,quietly=TRUE)) stop("Missing locked package: ",name)
  if (packageVersion(name)!=package_version(lock$Packages[[name]]$Version)) stop("Locked version mismatch: ",name)
}
cat("CASA_R_PINNED_ENVIRONMENT_VERIFIED\n")
