# Check or explicitly install required packages; no automatic installation by default.
source('.Rprofile')
args <- commandArgs(trailingOnly=TRUE)
required <- c('data.table','fixest','jsonlite','dqrng','fwildclusterboot')
missing <- required[!vapply(required,requireNamespace,logical(1),quietly=TRUE)]
if(length(missing) && '--install' %in% args){
 install.packages(missing,lib=.libPaths()[1])
 missing <- required[!vapply(required,requireNamespace,logical(1),quietly=TRUE)]
}
if(length(missing)) stop('Missing R packages: ',paste(missing,collapse=', '),'. Run this environment checker with --install, then retry.')
versions <- data.frame(package=required,version=vapply(required,function(p)as.character(packageVersion(p)),character(1)))
if('--record' %in% args){
 at <- match('--record',args)
 if(length(args)<=at) stop('Supply an output CSV after --record')
 write.csv(versions,args[at+1],row.names=FALSE)
}
expected <- 'data/required_packages.csv'
if(file.exists(expected)){
 known <- read.csv(expected,stringsAsFactors=FALSE)
 joined <- merge(versions,known,by='package',suffixes=c('_actual','_recorded'))
 if(any(joined$version_actual!=joined$version_recorded)) warning('Package versions differ from the recorded research run; exact numerical reproduction is not assured. See results/sessionInfo.txt and renv.lock.')
}
print(versions,row.names=FALSE)
cat('R runtime:',R.version.string,'\nAll required namespaces available.\n')
