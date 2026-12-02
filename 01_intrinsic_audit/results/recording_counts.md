# Recordings in the intrinsic audit (recounted 28 Nov 2026)

Source: the original dataset folders, compared with the file names in the audit export
(`results_full_eval/metrics_per_file_8metrics.csv`).

| Dataset | Audit files | Recordings contained | Basis |
|---|---|---|---|
| d1 EyeT4Empathy | 60 (Participant*.tsv) | 502 | one file per participant with all "Recording name" values (e.g. Participant0001: Recording1–8); dataset paper: 502 time series |
| d2 Eye-Tracking Autism | 25 (1.csv … 25.csv) | 437 participant sessions (406 with identified participant; 3,412 participant × trial segments) | each file = one experiment with several participants (column `Participant`) |
| d5 ETDD70 | 70 (Subject_*_combined_raw.csv) | 210 | per child T1, T4, T5 `*_raw.csv`, merged |
| d6 Hollywood Gaze | 59 (Subject_*_combined_raw.csv) | 2,492 | per participant 39–49 `.mat` clips (incl. 3 backup trials for 2703le), merged; 4 participant folders (1875td, 2327wn, 2401er, 2464ys) not in the audit |
| d7 Desktop Activities | 192 (P01–P24 × 8 activities) | 192 | no merging |
| **Total** | **406** | **3,833** | 406 × 25 pipelines = 10,150 file–pipeline observations |

The 2,317 files stated in the conference paper are the corpus file counts of its dataset table (742 + 311 + 480 + 516 + 268), not the audited recordings.
