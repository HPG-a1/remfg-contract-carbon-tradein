# Run this entry point from the unpacked replication directory.
args <- commandArgs(trailingOnly=TRUE)
if (length(args)>1L || (length(args)==1L && !args[1] %in% c("1","2","3","4","5","6","7","all"))) {
  stop("Usage: Rscript render.R [all|1|2|3|4|5|6|7]")
}
Sys.setenv(AOR_FIGURE=if(length(args)) args[1] else "all")
if (.Platform$OS.type=="windows") {
  suppressWarnings(Sys.setlocale("LC_CTYPE","Chinese_China.utf8"))
}
source("figures.R",encoding="UTF-8")


source("review_figures.R",encoding="UTF-8")
source("figure7.R",encoding="UTF-8")
