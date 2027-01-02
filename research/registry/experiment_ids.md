# Experiment numbers: old and new

Since 2027-01-01 (owner) an experiment is numbered by sub-study: `S<sub-study>-E<three digits>`, for
example `S1-E001`. Each sub-study counts from 001, so no blocks are reserved. Work that belongs to no
one sub-study is `S0`. New scripts are named `sN_eNNN_<slug>.py`, with outputs in `sN/eNNN/` on the drive.

Every experiment run as `EXP-NNNN` has a new number below, given in the order of the old ones within
its sub-study. **The old number stays valid as an alias.** It is kept in script names, drive folders,
sealed manifests, pushed commits, reports and the prose of older documents: the seals hold the hashes
of those scripts, scripts import one another by file name, and three read their registry entry by its old number.
`EXP-0078`, `0079`, `0090` to `0099`, `0146` to `0149` and `0151` to `0159` were held but never used, and are retired.

| Sub-study | Experiments so far | Next number |
|---|---|---|
| S0 Programme foundations and the sealed ledger (WP2, WP3, WP5), shared by all sub-studies | 7 | `S0-E008` |
| S1 Compressing small models for an earnings exam | 33 | `S1-E034` |
| S2 Replaying history without look-ahead | 66 | `S2-E067` |
| S3 The LLM as a probabilistic information processor | 31 | `S3-E032` |
| S4 Understanding models through small controlled experiments | 8 | `S4-E009` |

## S0: Programme foundations and the sealed ledger (WP2, WP3, WP5), shared by all sub-studies

| New | Old | Script |
|---|---|---|
| S0-E001 | EXP-0000 | `exp0000_feasibility_probes.py` |
| S0-E002 | EXP-0001 | `exp0001_forecast.py`, `exp0001_pool_count.py`, `exp0001_range_check.py`, `exp0001_ranges.py`, `exp0001_spot_check.py` |
| S0-E003 | EXP-0002 | `exp0002_edgar_census.py` |
| S0-E004 | EXP-0003 | `exp0003_guidance_pairs.py` |
| S0-E005 | EXP-0004 | `exp0004_company_split.py` |
| S0-E006 | none | `s0_e006_numbers_or_words.py`, `s0_e006_posthoc.py` |
| S0-E007 | none | `s0_e007_prospective.py` |

## S1: Compressing small models for an earnings exam

| New | Old | Script |
|---|---|---|
| S1-E001 | EXP-0005 | `exp0005_earnings_exam.py` |
| S1-E002 | EXP-0006 | `exp0006_s1a_compression_probes.py` |
| S1-E003 | EXP-0007 | `exp0007_s1b_headroom.py` |
| S1-E004 | EXP-0008 | `exp0008_earnings_exam_v0_1.py` |
| S1-E005 | EXP-0009 | `exp0009_s1b_slices.py` |
| S1-E006 | EXP-0010 | `exp0010_earnings_exam_v0_2.py` |
| S1-E007 | EXP-0011 | `exp0011_s1b_headroom_v0_2.py` |
| S1-E008 | EXP-0012 | `exp0012_s1b_rerun_slices.py` |
| S1-E009 | EXP-0013 | `exp0013_terse_teacher.py` |
| S1-E010 | EXP-0014 | `exp0014_s1c_distillation.py` |
| S1-E011 | EXP-0015 | `exp0015_s1c_slices.py` |
| S1-E012 | EXP-0016 | `exp0016_s1c_calculator.py` |
| S1-E013 | EXP-0017 | `exp0017_s1c_calc_distillation.py` |
| S1-E014 | EXP-0018 | `exp0018_s1c_calculator_inline.py` |
| S1-E015 | EXP-0019 | `exp0019_s1r_build.py` |
| S1-E016 | EXP-0050 | `exp0050_s1r_headroom.py` |
| S1-E017 | EXP-0051 | `exp0051_s1f_diagnostics.py` |
| S1-E018 | EXP-0052 | `exp0052_s1f_release_pull.py` |
| S1-E019 | EXP-0053 | `exp0053_s1r_build_v1.py` |
| S1-E020 | EXP-0054 | `exp0054_s1f_sheets.py` |
| S1-E021 | EXP-0055 | `exp0055_s1f_items.py` |
| S1-E022 | EXP-0056 | `exp0056_s1f_chains.py` |
| S1-E023 | EXP-0057 | `exp0057_s1r_v1_probe.py` |
| S1-E024 | EXP-0058 | `exp0058_s1f_sft_speed.py` |
| S1-E025 | EXP-0059 | `exp0059_s1f_main.py` |
| S1-E026 | EXP-0070 | `exp0070_s1f_factory_v2.py` |
| S1-E027 | EXP-0071 | `exp0071_s1f_factory_v21.py` |
| S1-E028 | EXP-0072 | `exp0072_s1f_main_readout.py` |
| S1-E029 | EXP-0073 | `exp0073_s1f_room_f2.py` |
| S1-E030 | EXP-0074 | `exp0074_s1f_heading_diag.py` |
| S1-E031 | EXP-0075 | `exp0075_s1f_factory_v22.py` |
| S1-E032 | EXP-0076 | `exp0076_s1f_heading_fix.py` |
| S1-E033 | EXP-0077 | `exp0077_s1f_f3_onpolicy.py` |

## S2: Replaying history without look-ahead

| New | Old | Script |
|---|---|---|
| S2-E001 | EXP-0020 | `exp0020_s2a_episodes.py` |
| S2-E002 | EXP-0021 | `exp0021_s2a_pull.py` |
| S2-E003 | EXP-0022 | `exp0022_s2a_sanitiser.py` |
| S2-E004 | EXP-0023 | `exp0023_s2a_dispatch.py` |
| S2-E005 | EXP-0024 | `exp0024_s2b_recall_probe.py` |
| S2-E006 | EXP-0025 | `exp0025_s2a_cli_dispatch.py` |
| S2-E007 | EXP-0026 | `exp0026_s2b_views.py` |
| S2-E008 | EXP-0027 | `exp0027_s2a_cli_dispatch_v2.py` |
| S2-E009 | EXP-0028 | `exp0028_s2b_attacker.py` |
| S2-E010 | EXP-0029 | `exp0029_s2b_rationale_audit.py` |
| S2-E011 | EXP-0030 | `exp0030_s2b_guided_redaction.py` |
| S2-E012 | EXP-0031 | `exp0031_s2b_rewrite.py` |
| S2-E013 | EXP-0032 | `exp0032_s2b_rewrite_v2.py` |
| S2-E014 | EXP-0033 | `exp0033_s2b_clean_attribution.py` |
| S2-E015 | EXP-0034 | `exp0034_s2a_base_effect.py` |
| S2-E016 | EXP-0035 | `exp0035_s2a_accounting_screen.py` |
| S2-E017 | EXP-0036 | `exp0036_s2b_skill_v1.py` |
| S2-E018 | EXP-0037 | `exp0037_s2a_exhibit_census.py` |
| S2-E019 | EXP-0038 | `exp0038_s2a_exhibit_text.py` |
| S2-E020 | EXP-0039 | `exp0039_s2a_ir_transcripts.py` |
| S2-E021 | EXP-0040 | `exp0040_s2a_av_transcripts.py` |
| S2-E022 | EXP-0041 | `exp0041_s2a_av_transcripts_v2.py` |
| S2-E023 | EXP-0042 | `exp0042_s2a_av_transcripts_v3.py` |
| S2-E024 | EXP-0043 | `exp0043_s2a_av_transcripts_all.py` |
| S2-E025 | EXP-0044 | `exp0044_s2a_av_transcripts_redact.py` |
| S2-E026 | EXP-0045 | `exp0045_s2a_call_texts.py` |
| S2-E027 | EXP-0046 | `exp0046_s2a_next_targets.py` |
| S2-E028 | EXP-0047 | `exp0047_s2b_call_pilot.py` |
| S2-E029 | EXP-0048 | `exp0048_s2_prospective.py` |
| S2-E030 | EXP-0049 | `exp0049_s2a_december_facts.py` |
| S2-E031 | EXP-0060 | `exp0060_s2a_name_test_v2.py` |
| S2-E032 | EXP-0061 | `exp0061_s2a_year_test_v2.py` |
| S2-E033 | EXP-0062 | `exp0062_s2a_hand_checked_years.py` |
| S2-E034 | EXP-0063 | `exp0063_s2_local_round_trip.py` |
| S2-E035 | EXP-0064 | `exp0064_s2_noise_engine.py` |
| S2-E036 | EXP-0065 | `exp0065_s2_noise_engine_v2.py` |
| S2-E037 | EXP-0066 | `exp0066_s2_base_blinding_v2.py` |
| S2-E038 | EXP-0067 | `exp0067_s2_marian_round_trip.py` |
| S2-E039 | EXP-0068 | `exp0068_s2_base_blinding_v21.py` |
| S2-E040 | EXP-0069 | `exp0069_s2_scenario_engine.py` |
| S2-E041 | EXP-0120 | `exp0120_s2_noise_engine_v3.py` |
| S2-E042 | EXP-0121 | `exp0121_s2_time_views.py` |
| S2-E043 | EXP-0122 | `exp0122_s2_prose_rewrites.py` |
| S2-E044 | EXP-0123 | `exp0123_s2_coarse_numbers.py` |
| S2-E045 | EXP-0124 | `exp0124_s2_base_blinding_v22.py` |
| S2-E046 | EXP-0125 | `exp0125_s2_base_blinding_v23.py` |
| S2-E047 | EXP-0126 | `exp0126_s2_where_recognised.py` |
| S2-E048 | EXP-0127 | `exp0127_s2_recall_by_label.py` |
| S2-E049 | EXP-0128 | `exp0128_s2_told_not_to_remember.py` |
| S2-E050 | EXP-0129 | `exp0129_s2_lineup.py` |
| S2-E051 | EXP-0130 | `exp0130_s2_time_by_leak.py` |
| S2-E052 | EXP-0131 | `exp0131_s2_open_text_again.py` |
| S2-E053 | EXP-0132 | `exp0132_s2_closed_book_again.py` |
| S2-E054 | EXP-0133 | `exp0133_s2_memory_or_ease.py` |
| S2-E055 | EXP-0134 | `exp0134_s2_tilt_shape.py` |
| S2-E056 | EXP-0135 | `exp0135_s2_brief_ladder.py` |
| S2-E057 | EXP-0136 | `exp0136_s2_rules_by_code.py` |
| S2-E058 | EXP-0137 | `exp0137_s2_replay_playbook.py` |
| S2-E059 | EXP-0138 | `exp0138_s2_matched_yardstick.py` |
| S2-E060 | EXP-0139 | `exp0139_s2_older_model_probe.py` |
| S2-E061 | EXP-0140 | `exp0140_s2_older_learner.py` |
| S2-E062 | EXP-0141 | `exp0141_s2_code_lessons.py` |
| S2-E063 | EXP-0142 | `exp0142_s2_vintage_ground.py` |
| S2-E064 | EXP-0143 | `exp0143_s2_straddle_lessons.py` |
| S2-E065 | EXP-0144 | `exp0144_s2_matched_control.py` |
| S2-E066 | EXP-0145 | `exp0145_s2_memory_dose.py` |

## S3: The LLM as a probabilistic information processor

| New | Old | Script |
|---|---|---|
| S3-E001 | EXP-0080 | `exp0080_s3a_env_v0.py` |
| S3-E002 | EXP-0081 | `exp0081_s3a_render_v0.py` |
| S3-E003 | EXP-0082 | `exp0082_s3a_score_v0.py` |
| S3-E004 | EXP-0083 | `exp0083_s3a_probe.py` |
| S3-E005 | EXP-0084 | `exp0084_s3a_env_l2_v0.py` |
| S3-E006 | EXP-0085 | `exp0085_s3a_probe2.py` |
| S3-E007 | EXP-0086 | `exp0086_s3a_form_l2_v0.py` |
| S3-E008 | EXP-0087 | `exp0087_s3a_explain.py` |
| S3-E009 | EXP-0088 | `exp0088_s3p_ledger_dev.py` |
| S3-E010 | EXP-0089 | `exp0089_s3p_prospective_v0.py` |
| S3-E011 | EXP-0100 | `exp0100_s3a_views_v0.py` |
| S3-E012 | EXP-0101 | `exp0101_s3a_env_l2c_v0.py` |
| S3-E013 | EXP-0102 | `exp0102_s3a_probe_l2c.py` |
| S3-E014 | EXP-0103 | `exp0103_s3a_env_words_v0.py` |
| S3-E015 | EXP-0104 | `exp0104_s3a_probe_words.py` |
| S3-E016 | EXP-0105 | `exp0105_s3a_experience_probe.py` |
| S3-E017 | EXP-0106 | `exp0106_s3a_lesson_probe.py` |
| S3-E018 | EXP-0107 | `exp0107_s3a_undeclared_v0.py` |
| S3-E019 | EXP-0108 | `exp0108_s3a_guard_probe.py` |
| S3-E020 | EXP-0109 | `exp0109_s3a_long_v0.py` |
| S3-E021 | EXP-0110 | `exp0110_s3_experiment03.py` |
| S3-E022 | EXP-0111 | `exp0111_s3a_loop_probe.py` |
| S3-E023 | EXP-0112 | `exp0112_s3_pools_as_units.py` |
| S3-E024 | EXP-0113 | `exp0113_s3a_env_outcomes_v0.py` |
| S3-E025 | EXP-0114 | `exp0114_s3a_outcomes_probe.py` |
| S3-E026 | EXP-0115 | `exp0115_s3a_loop_outcomes.py` |
| S3-E027 | EXP-0116 | `exp0116_s3_experiment03_outcomes.py` |
| S3-E028 | EXP-0117 | none (a data pull) |
| S3-E029 | EXP-0118 | `exp0118_s3p_track_record.py` |
| S3-E030 | EXP-0119 | `exp0119_s3p_stated_calibration.py` |
| S3-E031 | EXP-0150 | `exp0150_s3p_prospective_stated.py` |

## S4: Understanding models through small controlled experiments

| New | Old | Script |
|---|---|---|
| S4-E001 | none | `s4_e001_regime_probe.py`, `s4_e001_posthoc.py` |
| S4-E002 | none | `s4_e002_cross_arch_distill.py` |
| S4-E003 | none | `s4_e003_interchange.py`, `s4_e003_posthoc.py` |
| S4-E004 | none | `s4_e004_confirm_swaps.py` |
| S4-E005 | none | `s4_e005_screen.py`, `s4_e005_answer_judge.py`, `s4_e005_judge.py`, `s4_e005_posthoc.py` |
| S4-E006 | none | `s4_e006_judge_sizes.py`, `s4_e006_posthoc.py` |
| S4-E007 | none | `s4_e007_labels.py`, `s4_e007_judge.py`, `s4_e007_posthoc.py`, `s4_e007_export.py`, `s4_e007_judge.mjs` |
| S4-E008 | none | `s4_e008_game.mjs`, `s4_e008_advice.py`, `s4_e008_posthoc.py`, `s4_e008_export.mjs` |
