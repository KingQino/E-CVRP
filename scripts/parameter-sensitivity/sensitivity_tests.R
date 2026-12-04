# Wilcoxon signed-rank tests of every configuration against the reference (d, lambda) = (2.0, 0.02):
# two-sided, on the per-instance relative differences (delta_pct), exact = FALSE, correct = TRUE; Holm over the
# 29 non-reference configurations.
# Usage: Rscript sensitivity_tests.R <parameter-sensitivity directory> [reference id]
args <- commandArgs(trailingOnly = TRUE)
root <- args[[1]]
reference <- if (length(args) > 1) args[[2]] else "dc-s2p0-c0p02"
details <- read.delim(file.path(root, "analysis", "config-instance-details.tsv"))
safe_wilcox <- function(values) {
  values <- values[is.finite(values)]
  if (length(values) == 0 || all(abs(values) <= 1e-12)) return(1.0)
  suppressWarnings(wilcox.test(values, mu = 0, exact = FALSE, correct = TRUE)$p.value)
}
configs <- setdiff(unique(details$config), reference)
tests <- do.call(rbind, lapply(configs, function(config) {
  x <- details$delta_pct[details$config == config]
  data.frame(config = config, instances = length(x), mean_delta_pct = mean(x), wilcoxon_p = safe_wilcox(x))
}))
tests$wilcoxon_holm <- p.adjust(tests$wilcoxon_p, method = "holm")
write.table(tests, file.path(root, "analysis", "config-wilcoxon.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)
print(tests[order(tests$mean_delta_pct), ], digits = 4, row.names = FALSE)
