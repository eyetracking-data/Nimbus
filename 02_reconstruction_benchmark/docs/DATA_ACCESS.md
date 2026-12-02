# Raw dataset access and input layout

The `20 × 5` experiment uses five **publicly obtainable but separately licensed** eye-tracking datasets. Raw coordinates are intentionally excluded from this release. Obtain the original datasets under their own terms and reproduce their expected folder structure under `data/raw/`, or set `NIMBUS_DATA_ROOT` to the existing parent folder.

| Internal code in executed notebook | Dataset | Expected directory relative to `NIMBUS_DATA_ROOT` | Reader pattern |
|---|---|---|---|
| `d1` | EyeT4Empathy | `01_EyeT4Empathy/EyeT/EyeT` | `*.csv` |
| `d2` | Eye-Tracking Autism | `02_Autism_EyeTracking/Eye-tracking Output` | `*.csv` |
| `d5` | ETDD70 | `05_ETDD70_Dyslexia/13332134/data/data` | `*_raw.csv` |
| `d6` | Hollywood Gaze | `06_Hollywood_Gaze/GazeData/NV` | `**/*.csv` |
| `d7` | Desktop Activities | `07_Desktop_Activities/archive/dataset_normalised_5mins` | `*.csv` |

The internal codes intentionally skip `d3` and `d4`: they reflect the exact execution notebook, not the order of datasets in the paper. **Do not rename codes without updating every result table.** The Hollywood reader uses *existing CSV exports*; it does not convert MATLAB `.mat` files. Desktop Activities is the pre-normalised export supplied in the source collection.

Example source landing pages identified in the study manuscript (verify terms, current versions and links before reuse):
- EyeT4Empathy: https://www.kaggle.com/datasets/priyankraval/eyet4empathy-eye-movement-and-empathy-dataset
- Eye-Tracking Autism: https://www.kaggle.com/datasets/imtkaggleteam/eye-tracking-autism
- ETDD70: https://doi.org/10.5281/zenodo.13332134
- Hollywood Gaze: https://osf.io/g64tk/
- Desktop Activities: https://www.kaggle.com/datasets/namratasri01/eye-movement-data-set-for-desktop-activities

### Exact selected files

`data/selected_recordings_manifest.csv` identifies the 100 files selected in the completed run. The analysis source `data/dataset_inventory.csv` reports the original parsed lengths; **experiment evaluation truncated each recording to at most 3,000 samples**. Sampling used deterministic positions along each dataset's sorted list, *not random sampling*. Some subjects may contribute multiple recordings. Exact file lists and third-party dataset versions should be pinned by users who aim to perform an independent raw-data replication.

### Set the raw data root

Linux / macOS:
```bash
export NIMBUS_DATA_ROOT="/path/to/01_Datensaetze_Original"
```

Windows PowerShell:
```powershell
$env:NIMBUS_DATA_ROOT = 'D:\data\01_Datensaetze_Original'
```

When the variable is absent, the experiment notebook searches `data/raw/` relative to the launched repository root. The notebook expects its exact subfolders and selected file variants to be available; partial availability can change the sampled set.
