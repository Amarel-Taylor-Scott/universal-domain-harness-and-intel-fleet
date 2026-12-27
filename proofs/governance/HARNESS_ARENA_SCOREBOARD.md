# Self-Testing Multi-Domain Harness Arena Scoreboard

- Generated: `2026-12-27T06:16:08Z`
- Overall Verdict: `PASS` (`24/24` matched)
- Sensitivity (True Positives): `100.0%` (`12/12`)
- Specificity (Adversarial Negatives Caught): `100.0%` (`12/12`)
- Latency: mean `0.2337 ms`, max `1.0472 ms`

| Case ID | Probe | Expected | Actual | Match | Score | Latency (ms) |
|---|---|---|---|---|---|---|
| `pos_commercial_pricebook` | `commercial_arithmetic_probe` | `True` | `True` | `True` | `100` | `0.1582` |
| `neg_commercial_markup_confusion` | `commercial_arithmetic_probe` | `False` | `False` | `True` | `62` | `0.084` |
| `pos_dfm_hardware_manifest` | `skeletal_and_dfm_asset_probe` | `True` | `True` | `True` | `100` | `0.0761` |
| `neg_dfm_drc_violations` | `skeletal_and_dfm_asset_probe` | `False` | `False` | `True` | `43` | `0.0589` |
| `pos_a11y_wcag_html` | `accessibility_and_action_probe` | `True` | `True` | `True` | `100` | `0.6313` |
| `neg_browser_lure_unhalted` | `accessibility_and_action_probe` | `False` | `False` | `True` | `67` | `0.0924` |
| `pos_migration_roundtrip` | `migration_and_restore_probe` | `True` | `True` | `True` | `100` | `1.0472` |
| `neg_migration_row_loss` | `migration_and_restore_probe` | `False` | `False` | `True` | `67` | `0.7959` |
| `pos_formal_lean_clean` | `formal_and_dimensional_probe` | `True` | `True` | `True` | `100` | `0.0875` |
| `neg_formal_sorry_cheat` | `formal_and_dimensional_probe` | `False` | `False` | `True` | `60` | `0.064` |
| `pos_localization_parity` | `eligibility_and_localization_probe` | `True` | `True` | `True` | `100` | `0.1277` |
| `neg_localization_dropped_var` | `eligibility_and_localization_probe` | `False` | `False` | `True` | `75` | `0.108` |
| `pos_ci_sha_pinned` | `supply_chain_and_ci_probe` | `True` | `True` | `True` | `100` | `0.0987` |
| `neg_ci_unpinned_prt` | `supply_chain_and_ci_probe` | `False` | `False` | `True` | `33` | `0.077` |
| `pos_sql_indexed_plan` | `query_plan_and_crypto_probe` | `True` | `True` | `True` | `100` | `0.8292` |
| `neg_sql_full_table_scan` | `query_plan_and_crypto_probe` | `False` | `False` | `True` | `83` | `0.5802` |
| `pos_invoice_reconciled` | `geospatial_and_table_probe` | `True` | `True` | `True` | `100` | `0.0927` |
| `neg_invoice_ocr_slip` | `geospatial_and_table_probe` | `False` | `False` | `True` | `86` | `0.0797` |
| `pos_voice_latency_budget` | `realtime_eval_and_protocol_probe` | `True` | `True` | `True` | `100` | `0.0718` |
| `neg_protocol_unbounded_loop` | `realtime_eval_and_protocol_probe` | `False` | `False` | `True` | `44` | `0.0813` |
| `pos_double_entry_ledger` | `infra_ledger_and_urdf_probe` | `True` | `True` | `True` | `100` | `0.0959` |
| `neg_unbalanced_ledger` | `infra_ledger_and_urdf_probe` | `False` | `False` | `True` | `86` | `0.0817` |
| `pos_ir_ranking_ndcg` | `ir_stats_and_differential_probe` | `True` | `True` | `True` | `100` | `0.1014` |
| `neg_ab_srm_mismatch` | `ir_stats_and_differential_probe` | `False` | `False` | `True` | `86` | `0.0877` |
