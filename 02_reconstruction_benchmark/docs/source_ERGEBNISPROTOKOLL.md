# NIMBUS — Ergebnisprotokoll der 20×5-Kohorte

**Quelle:** 100 beobachtete Aufzeichnungen (je 20 aus 5 Datensätzen), je 3.000 Samples, 25 Original-Pipelines, 3 Maskierungsprotokolle, 13 Signalzustände.
**Umfang:** 97.500 Pipeline-Ergebniszeilen; 100 verschiedene Aufzeichnungen; 74.100 numerisch auswertbare RMSE-Zeilen; 23.400 Zeilen ohne Rekonstruktions-RMSE.

## Spearman RMSE-Rangstabilität bei Stufe 0,20 (XY, Median je Datensatz)
| dataset_code       |   Missingness |   Noise |   Outliers |   Combined |
|:-------------------|--------------:|--------:|-----------:|-----------:|
| EyeT4Empathy       |         0.986 |   0.868 |     -0.086 |      0.09  |
| Autism             |         0.961 |   0.923 |      0.586 |      0.667 |
| ETDD70             |         0.966 |   0.687 |      0.03  |      0.116 |
| Hollywood Gaze     |         0.948 |   0.913 |      0.183 |      0.164 |
| Desktop Activities |         0.968 |   0.964 |      0.212 |      0.146 |

## Hinweise für Methods/Limitations
- Nicht zufällige, deterministisch nach Dateinamen breit verteilte 20-Dateien-Auswahl je Datensatz (linspace über sortierte Dateiliste).
- Maximal erste 3.000 Samples jeder Datei; ein Masken-Shift; 10 % Evaluationsmaske.
- Stufe 0,20 bei Outliers bezeichnet die Amplitude; 3 % der nicht maskierten Positionen werden gestört.
- 2D- und 1D-RMSE sind verschieden definiert: nicht roh über Protokolle vergleichen.
- P01–P06 rekonstruieren maskierte Punkte nicht: Coverage 0, RMSE NaN (nicht null).
- Rekonstruktion ist gegen ursprünglich beobachtete Koordinaten, nicht gegen eine wahre latente Gaze-Trajektorie.
- Rohdaten-Missingness durch Parser-Vorbehandlung nicht mehr repräsentiert.
- Ein erkennbares Hollywood-Gaze-Cluster; Autism-Probandenkennungen unbekannt; keine verlässliche 5-Datensatz-Populationsinferenz.
- Acht publizierte Metriken, aber KL und Shannon hier deterministisch abhängig.
- Datensatz Desktop Activities aus einem bereits normalisiert benannten Unterordner.
- Intrinsik-Korrelationen über 19 RMSE-vergleichbare Pipelines und kleine heterogene Cluster nur explorativ.
- Pipelinefamilien in der maximin-25er-Auswahl nicht orthogonal balanciert, deshalb keine kausalen Haupteffekte.

## Generierte Abbildungen
- Fig. 01: studiendesign_20_je_datensatz – `results/figures/01_studiendesign_20_je_datensatz.png`
- Fig. 02: abtastfrequenzen – `results/figures/02_abtastfrequenzen.png`
- Fig. 03: coverage_25_pipelines – `results/figures/03_coverage_25_pipelines.png`
- Fig. 04: rmse_original_getrennt_nach_maskierung – `results/figures/04_rmse_original_getrennt_nach_maskierung.png`
- Fig. 05: baseline_rmse_xy_pipeline_heatmap – `results/figures/05_baseline_rmse_xy_pipeline_heatmap.png`
- Fig. 06: baseline_rmse_ranking_xy – `results/figures/06_baseline_rmse_ranking_xy.png`
- Fig. 07: paarweiser_rmse_anstieg_nach_datensatz – `results/figures/07_paarweiser_rmse_anstieg_nach_datensatz.png`
- Fig. 08: relative_rmse_aenderung_drei_maskierungen – `results/figures/08_relative_rmse_aenderung_drei_maskierungen.png`
- Fig. 09: dosis_wirkung_relative_rmse – `results/figures/09_dosis_wirkung_relative_rmse.png`
- Fig. 10: rmse_prozentuale_veraenderung_heatmap – `results/figures/10_rmse_prozentuale_veraenderung_heatmap.png`
- Fig. 11: haeufigste_rmse_beste_pipelines – `results/figures/11_haeufigste_rmse_beste_pipelines.png`
- Fig. 12: ausreisser_rmse_ranking_pipeline – `results/figures/12_ausreisser_rmse_ranking_pipeline.png`
- Fig. 13: outlier_methoden_pipeline_rang – `results/figures/13_outlier_methoden_pipeline_rang.png`
- Fig. 14: spearman_rangstabilitaet_drei_masken – `results/figures/14_spearman_rangstabilitaet_drei_masken.png`
- Fig. 15: spearman_rangstabilitaet_heatmap_xy – `results/figures/15_spearman_rangstabilitaet_heatmap_xy.png`
- Fig. 16: kendall_rangstabilitaet_heatmap_xy – `results/figures/16_kendall_rangstabilitaet_heatmap_xy.png`
- Fig. 17: ranking_bootstrap_ci_bei_stufe20 – `results/figures/17_ranking_bootstrap_ci_bei_stufe20.png`
- Fig. 18: missingness_versus_outliers_gepaarter_rangunterschied – `results/figures/18_missingness_versus_outliers_gepaarter_rangunterschied.png`
- Fig. 19: korrelation_signed_missing_alle_acht_metriken – `results/figures/19_korrelation_signed_missing_alle_acht_metriken.png`
- Fig. 20: korrelation_signed_noise_alle_acht_metriken – `results/figures/20_korrelation_signed_noise_alle_acht_metriken.png`
- Fig. 21: korrelation_signed_outliers_alle_acht_metriken – `results/figures/21_korrelation_signed_outliers_alle_acht_metriken.png`
- Fig. 22: korrelation_signed_combined_alle_acht_metriken – `results/figures/22_korrelation_signed_combined_alle_acht_metriken.png`
- Fig. 23: korrelation_absolute_missing_alle_acht_metriken – `results/figures/23_korrelation_absolute_missing_alle_acht_metriken.png`
- Fig. 24: korrelation_absolute_noise_alle_acht_metriken – `results/figures/24_korrelation_absolute_noise_alle_acht_metriken.png`
- Fig. 25: korrelation_absolute_outliers_alle_acht_metriken – `results/figures/25_korrelation_absolute_outliers_alle_acht_metriken.png`
- Fig. 26: korrelation_absolute_combined_alle_acht_metriken – `results/figures/26_korrelation_absolute_combined_alle_acht_metriken.png`
- Fig. 27: lempel_ziv_rmse_spearman_dosisverlauf – `results/figures/27_lempel_ziv_rmse_spearman_dosisverlauf.png`
- Fig. 28: metrikkorrelation_etdd70_bootstrap_kis – `results/figures/28_metrikkorrelation_etdd70_bootstrap_kis.png`
- Fig. 29: lempel_ziv_korrelation_verteilung – `results/figures/29_lempel_ziv_korrelation_verteilung.png`
- Fig. 30: delta_path_length_je_stoerung – `results/figures/30_delta_path_length_je_stoerung.png`
- Fig. 31: delta_vel_mean_je_stoerung – `results/figures/31_delta_vel_mean_je_stoerung.png`
- Fig. 32: delta_vel_std_je_stoerung – `results/figures/32_delta_vel_std_je_stoerung.png`
- Fig. 33: delta_sample_count_je_stoerung – `results/figures/33_delta_sample_count_je_stoerung.png`
- Fig. 34: delta_shannon_entropy_je_stoerung – `results/figures/34_delta_shannon_entropy_je_stoerung.png`
- Fig. 35: delta_kl_divergence_je_stoerung – `results/figures/35_delta_kl_divergence_je_stoerung.png`
- Fig. 36: delta_gini_coeff_je_stoerung – `results/figures/36_delta_gini_coeff_je_stoerung.png`
- Fig. 37: delta_lz_complexity_je_stoerung – `results/figures/37_delta_lz_complexity_je_stoerung.png`
- Fig. 38: intrinsische_metriken_korrelationsmatrix – `results/figures/38_intrinsische_metriken_korrelationsmatrix.png`
- Fig. 39: shannon_kl_redudanz_scatter – `results/figures/39_shannon_kl_redudanz_scatter.png`
- Fig. 40: tie_rate_nach_datensatz_und_maskierung – `results/figures/40_tie_rate_nach_datensatz_und_maskierung.png`
- Fig. 41: top5_overlap_nach_datensatz_und_maskierung – `results/figures/41_top5_overlap_nach_datensatz_und_maskierung.png`
- Fig. 42: top5_ambiguitaet – `results/figures/42_top5_ambiguitaet.png`
- Fig. 43: wilcoxon_fdr_heatmap_xy – `results/figures/43_wilcoxon_fdr_heatmap_xy.png`
- Fig. 44: ausreisser_rmse_cluster_bootstrap_drei_masken – `results/figures/44_ausreisser_rmse_cluster_bootstrap_drei_masken.png`
- Fig. 45: file_vs_cluster_robustheit_rangmedian – `results/figures/45_file_vs_cluster_robustheit_rangmedian.png`
- Fig. 46: 25_pipelines_8metriken_baseline_d1 – `results/figures/46_25_pipelines_8metriken_baseline_d1.png`
- Fig. 47: 25_pipelines_8metriken_baseline_d2 – `results/figures/47_25_pipelines_8metriken_baseline_d2.png`
- Fig. 48: 25_pipelines_8metriken_baseline_d5 – `results/figures/48_25_pipelines_8metriken_baseline_d5.png`
- Fig. 49: 25_pipelines_8metriken_baseline_d6 – `results/figures/49_25_pipelines_8metriken_baseline_d6.png`
- Fig. 50: 25_pipelines_8metriken_baseline_d7 – `results/figures/50_25_pipelines_8metriken_baseline_d7.png`
- Fig. 51: 25_pipelines_8metriken_outliers_d1 – `results/figures/51_25_pipelines_8metriken_outliers_d1.png`
- Fig. 52: 25_pipelines_8metriken_outliers_d2 – `results/figures/52_25_pipelines_8metriken_outliers_d2.png`
- Fig. 53: 25_pipelines_8metriken_outliers_d5 – `results/figures/53_25_pipelines_8metriken_outliers_d5.png`
- Fig. 54: 25_pipelines_8metriken_outliers_d6 – `results/figures/54_25_pipelines_8metriken_outliers_d6.png`
- Fig. 55: 25_pipelines_8metriken_outliers_d7 – `results/figures/55_25_pipelines_8metriken_outliers_d7.png`
- Fig. 56: 25_pipelines_rang_baseline_alle_drei_masken – `results/figures/56_25_pipelines_rang_baseline_alle_drei_masken.png`
- Fig. 57: 25_pipelines_rang_outliers_alle_drei_masken – `results/figures/57_25_pipelines_rang_outliers_alle_drei_masken.png`
- Fig. 58: 25_pipelines_pairwise_winrates_original_vs_outlier – `results/figures/58_25_pipelines_pairwise_winrates_original_vs_outlier.png`

## Tabelle und Code
Die Ergebnis-CSVs liegen unter `results/tables`; die Reproduzierbarkeitsdaten unter `data`. Keine Original-Eye-Tracking-Rohdaten enthalten.