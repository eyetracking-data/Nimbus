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

Selection criterion (article, Section 3.2): each configuration is one-hot encoded over six
fields (MV, OUT, NORM, Butterworth, Fourier, CAP; 17 bits). Starting from four fixed seed recipes (see `select_pipelines.py`),
the candidate c maximising q(c;S) = min_{p in S} d(c,p) - 0.15 P(c;S) is added until 25
recipes are selected, where d is the Hamming distance and P a chi-square-type penalty for
unbalanced level frequencies. Ties are resolved by the fixed candidate order.
