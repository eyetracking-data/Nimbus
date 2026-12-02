# Files and main columns

`data/per_recording.csv.gz` is the main **recording × pipeline × mask × perturbation** analysis input; it has 97,500 rows and includes `dataset_code`, `file`, `mask_protocol`, `state`, `severity`, `pipeline_id`, `rmse_xy`, `coverage`, and eight `delta_*` metric fields. Despite its historical name, this is a derived analysis table, **not** a full raw recording dataset. The `rmse_xy` key is an original export field and may hold the 1D RMSE for X-only or Y-only masks, according to `mask_protocol`.

`data/metric_correlation_per_recording.csv.gz`: 62,400 per-recording metric–RMSE correlation summaries by delta orientation (`signed` or `absolute`); missing values can represent no comparability. `data/ranking_per_recording.csv.gz`: within-recording RMSE rank stability under perturbations; `data/tie_diagnostics.csv`: tied pipeline outputs. `data/dataset_inventory.csv`: 100 selected source recordings, metadata and approximate frequency. `data/pipelines_25.csv`: exact original configurations.

`results/tables/`: original analytical CSV exports, including the corrected comprehensive P01–P25 profiles. `results/figures/`: 58 main exploratory images plus 25 per-pipeline profile images; labels in some archived figures are German because they preserve the executed notebook. `paper_figures/`: selected English, manuscript-ready images, plus recovered original NIMBUS figures. `archive/exploratory_night/`: explicitly **not** part of the 100-recording primary analysis.

Some columns are called `subject_id`, `stat_cluster` and `subject_identified`; these are **derived identifiers inferred from file names** and should not be interpreted as verified subject identities. Review ethics, consent and licences before publishing record-level derived results.
