# Pre-publication checklist

- [ ] Confirm rights and ethical permission to publish **record-level derived results**, including pseudonymous participant codes and filenames.
- [ ] Check the terms for each of five third-party datasets and cite original dataset creators.
- [ ] Pin full dataset versions and selected source files. Avoid sharing raw recordings unless authorised.
- [x] Historical audit sample count resolved: 406 audit files with 3,833 recordings (see `../01_intrinsic_audit/results/recording_counts.md`); 2,317 are the corpus file counts.
- [x] Composite-screening values reproduced exactly by `../01_intrinsic_audit/code/nimbus_score.py`.
- [ ] Run `python scripts/verify_release.py` and inspect its output before pushing.
- [ ] Add an actual project licence **only after the authors choose one**; none is imposed by this package.
- [ ] Preserve the provenance and citation of the ADBIS 2026 NIMBUS conference publication.
- [x] Published as `02_reconstruction_benchmark/` inside the NIMBUS repository.
- [ ] Note that some figures and notebooks contain exploratory results and are not all necessary for the paper's central claims.
