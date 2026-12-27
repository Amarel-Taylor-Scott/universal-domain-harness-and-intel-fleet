# Grid-governed Rattle / R reproducible pipeline for OpenInvestigator Harness (Editorial Minimal)
# Compatible with Rattle log export and headless Rscript execution.
set.seed(42)
receipt <- sprintf('{"profile":"%s","lang":"rattle","style":"%s","provenance_tag":"modeled"}', 'open-investigator', 'editorial_minimal')
cat(receipt, '\n')
