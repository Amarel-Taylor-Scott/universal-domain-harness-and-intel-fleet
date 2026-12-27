# Self-Testing Multi-Domain Harness Arena Scoreboard

- Generated: `2026-12-27T06:54:34Z`
- Overall Verdict: `PASS` (`28/28` matched)
- Sensitivity (True Positives): `100.0%` (`14/14`)
- Specificity (Adversarial Negatives Caught): `100.0%` (`14/14`)
- Latency: mean `0.8237 ms`, max `4.089 ms`

| Case ID | Probe | Expected | Actual | Match | Score | Latency (ms) |
|---|---|---|---|---|---|---|
| `pos_commercial_pricebook` | `commercial_arithmetic_probe` | `True` | `True` | `True` | `100` | `0.2534` |
| `neg_commercial_markup_confusion` | `commercial_arithmetic_probe` | `False` | `False` | `True` | `62` | `0.1636` |
| `pos_dfm_hardware_manifest` | `skeletal_and_dfm_asset_probe` | `True` | `True` | `True` | `100` | `0.1429` |
| `neg_dfm_drc_violations` | `skeletal_and_dfm_asset_probe` | `False` | `False` | `True` | `43` | `0.0913` |
| `pos_a11y_wcag_html` | `accessibility_and_action_probe` | `True` | `True` | `True` | `100` | `3.0752` |
| `neg_browser_lure_unhalted` | `accessibility_and_action_probe` | `False` | `False` | `True` | `67` | `0.2173` |
| `pos_migration_roundtrip` | `migration_and_restore_probe` | `True` | `True` | `True` | `100` | `2.8136` |
| `neg_migration_row_loss` | `migration_and_restore_probe` | `False` | `False` | `True` | `67` | `1.6966` |
| `pos_formal_lean_clean` | `formal_and_dimensional_probe` | `True` | `True` | `True` | `100` | `0.1335` |
| `neg_formal_sorry_cheat` | `formal_and_dimensional_probe` | `False` | `False` | `True` | `60` | `0.0903` |
| `pos_localization_parity` | `eligibility_and_localization_probe` | `True` | `True` | `True` | `100` | `4.089` |
| `neg_localization_dropped_var` | `eligibility_and_localization_probe` | `False` | `False` | `True` | `75` | `0.287` |
| `pos_ci_sha_pinned` | `supply_chain_and_ci_probe` | `True` | `True` | `True` | `100` | `0.1609` |
| `neg_ci_unpinned_prt` | `supply_chain_and_ci_probe` | `False` | `False` | `True` | `33` | `0.0912` |
| `pos_sql_indexed_plan` | `query_plan_and_crypto_probe` | `True` | `True` | `True` | `100` | `1.5737` |
| `neg_sql_full_table_scan` | `query_plan_and_crypto_probe` | `False` | `False` | `True` | `83` | `1.0629` |
| `pos_invoice_reconciled` | `geospatial_and_table_probe` | `True` | `True` | `True` | `100` | `1.2271` |
| `neg_invoice_ocr_slip` | `geospatial_and_table_probe` | `False` | `False` | `True` | `86` | `0.2783` |
| `pos_voice_latency_budget` | `realtime_eval_and_protocol_probe` | `True` | `True` | `True` | `100` | `0.1473` |
| `neg_protocol_unbounded_loop` | `realtime_eval_and_protocol_probe` | `False` | `False` | `True` | `44` | `1.0516` |
| `pos_double_entry_ledger` | `infra_ledger_and_urdf_probe` | `True` | `True` | `True` | `100` | `0.1604` |
| `neg_unbalanced_ledger` | `infra_ledger_and_urdf_probe` | `False` | `False` | `True` | `86` | `0.1309` |
| `pos_ir_ranking_ndcg` | `ir_stats_and_differential_probe` | `True` | `True` | `True` | `100` | `0.1691` |
| `neg_ab_srm_mismatch` | `ir_stats_and_differential_probe` | `False` | `False` | `True` | `86` | `0.1131` |
| `pos_persistent_investigation_closure` | `investigation_persistence_probe` | `True` | `True` | `True` | `100` | `0.225` |
| `neg_premature_closure_1hop_unfalsified` | `investigation_persistence_probe` | `False` | `False` | `True` | `33` | `0.3401` |
| `pos_spatiotemporal_5w1h_clean` | `spatiotemporal_5w1h_probe` | `True` | `True` | `True` | `100` | `2.7978` |
| `neg_spatiotemporal_missed_bilocation` | `spatiotemporal_5w1h_probe` | `False` | `False` | `True` | `89` | `0.4811` |
