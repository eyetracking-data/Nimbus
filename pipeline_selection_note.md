# Pipeline Selection Note

The full preprocessing design space contains 288 valid configurations:
4 missing-value methods × 4 outlier methods × 3 normalization methods ×
3 filtering options × 2 capping options.

The paper evaluates 25 representative pipelines selected by a deterministic
maximin strategy. This subset is intended as a space-filling screening set, not
as an exhaustive optimisation over all possible configurations.

The conclusions should therefore be interpreted at the level of preprocessing
families rather than as claims about a universally optimal individual pipeline.
The released implementation supports extending the audit to all 288
configurations or to alternative representative subsets.
