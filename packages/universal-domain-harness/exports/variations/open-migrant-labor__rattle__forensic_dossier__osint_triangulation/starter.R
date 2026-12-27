# Grid-governed Rattle / R reproducible pipeline for OpenMigrantLabor Harness (Forensic Evidentiary Dossier)
# Compatible with Rattle log export and headless Rscript execution.
set.seed(42)
receipt <- sprintf('{"profile":"%s","lang":"rattle","style":"%s","provenance_tag":"modeled"}', 'open-migrant-labor', 'forensic_dossier')
cat(receipt, '\n')
