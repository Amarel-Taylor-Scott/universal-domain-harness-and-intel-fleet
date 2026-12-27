# Self-Testing Multi-Domain Harness Arena Scoreboard

- Generated: `2026-12-27T07:30:59Z`
- Overall Verdict: `PASS` (`32/32` matched)
- Sensitivity (True Positives): `100.0%` (`16/16`)
- Specificity (Adversarial Negatives Caught): `100.0%` (`16/16`)
- Latency: mean `0.3758 ms`, max `1.4992 ms`

| Case ID | Probe | Expected | Actual | Match | Score | Latency (ms) |
|---|---|---|---|---|---|---|
| `pos_commercial_pricebook` | `commercial_arithmetic_probe` | `True` | `True` | `True` | `100` | `0.2584` |
| `neg_commercial_markup_confusion` | `commercial_arithmetic_probe` | `False` | `False` | `True` | `62` | `0.1479` |
| `pos_dfm_hardware_manifest` | `skeletal_and_dfm_asset_probe` | `True` | `True` | `True` | `100` | `0.1214` |
| `neg_dfm_drc_violations` | `skeletal_and_dfm_asset_probe` | `False` | `False` | `True` | `43` | `0.0994` |
| `pos_a11y_wcag_html` | `accessibility_and_action_probe` | `True` | `True` | `True` | `100` | `1.0262` |
| `neg_browser_lure_unhalted` | `accessibility_and_action_probe` | `False` | `False` | `True` | `67` | `0.163` |
| `pos_migration_roundtrip` | `migration_and_restore_probe` | `True` | `True` | `True` | `100` | `1.4992` |
| `neg_migration_row_loss` | `migration_and_restore_probe` | `False` | `False` | `True` | `67` | `0.9008` |
| `pos_formal_lean_clean` | `formal_and_dimensional_probe` | `True` | `True` | `True` | `100` | `0.0896` |
| `neg_formal_sorry_cheat` | `formal_and_dimensional_probe` | `False` | `False` | `True` | `60` | `0.0619` |
| `pos_localization_parity` | `eligibility_and_localization_probe` | `True` | `True` | `True` | `100` | `0.1285` |
| `neg_localization_dropped_var` | `eligibility_and_localization_probe` | `False` | `False` | `True` | `75` | `0.131` |
| `pos_ci_sha_pinned` | `supply_chain_and_ci_probe` | `True` | `True` | `True` | `100` | `0.137` |
| `neg_ci_unpinned_prt` | `supply_chain_and_ci_probe` | `False` | `False` | `True` | `33` | `0.0891` |
| `pos_sql_indexed_plan` | `query_plan_and_crypto_probe` | `True` | `True` | `True` | `100` | `1.0296` |
| `neg_sql_full_table_scan` | `query_plan_and_crypto_probe` | `False` | `False` | `True` | `83` | `0.9296` |
| `pos_invoice_reconciled` | `geospatial_and_table_probe` | `True` | `True` | `True` | `100` | `0.1813` |
| `neg_invoice_ocr_slip` | `geospatial_and_table_probe` | `False` | `False` | `True` | `86` | `0.1333` |
| `pos_voice_latency_budget` | `realtime_eval_and_protocol_probe` | `True` | `True` | `True` | `100` | `0.1148` |
| `neg_protocol_unbounded_loop` | `realtime_eval_and_protocol_probe` | `False` | `False` | `True` | `44` | `0.151` |
| `pos_double_entry_ledger` | `infra_ledger_and_urdf_probe` | `True` | `True` | `True` | `100` | `0.1619` |
| `neg_unbalanced_ledger` | `infra_ledger_and_urdf_probe` | `False` | `False` | `True` | `86` | `0.3212` |
| `pos_ir_ranking_ndcg` | `ir_stats_and_differential_probe` | `True` | `True` | `True` | `100` | `1.072` |
| `neg_ab_srm_mismatch` | `ir_stats_and_differential_probe` | `False` | `False` | `True` | `86` | `0.2195` |
| `pos_persistent_investigation_closure` | `investigation_persistence_probe` | `True` | `True` | `True` | `100` | `0.2808` |
| `neg_premature_closure_1hop_unfalsified` | `investigation_persistence_probe` | `False` | `False` | `True` | `33` | `0.1897` |
| `pos_spatiotemporal_5w1h_clean` | `spatiotemporal_5w1h_probe` | `True` | `True` | `True` | `100` | `0.429` |
| `neg_spatiotemporal_missed_bilocation` | `spatiotemporal_5w1h_probe` | `False` | `False` | `True` | `89` | `0.417` |
| `pos_verbatim_transcript_and_causal_clean` | `verbatim_transcript_and_causal_probe` | `True` | `True` | `True` | `100` | `0.2852` |
| `neg_verbatim_missed_impeachment_and_backward_causal` | `verbatim_transcript_and_causal_probe` | `False` | `False` | `True` | `73` | `0.2212` |
| `pos_calibrated_scorecard_honest` | `benchmark_execution_scorecard_probe` | `True` | `True` | `True` | `100` | `0.7639` |
| `neg_tampered_scorecard_summary` | `benchmark_execution_scorecard_probe` | `False` | `False` | `True` | `33` | `0.2714` |
