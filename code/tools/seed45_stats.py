# -*- coding: utf-8 -*-
"""Descriptive statistics for the extended seed-3/4 evaluation (Tables 5-6).

The manuscript reports means, SDs and seed-matched paired differences
descriptively; it does not use small-sample significance rankings.
Run: python code/tools/seed45_stats.py
"""
import numpy as np

SEEDS = [0, 1, 2, 3]
VALID = [0, 1, 2, 3]  # baseline seed 4 is excluded (non-finite validation losses)

M50 = {
    "baseline": [0.5620, 0.5552, 0.5556, 0.5547, 0.0029],
    "dfm_v2": [0.5952, 0.5541, 0.6007, 0.5774, 0.5731],
    "dfdym": [0.5789, 0.5961, 0.5676, 0.5711, 0.5769],
}
M95 = {
    "baseline": [0.3630, 0.3652, 0.3650, 0.3695, 0.0008],
    "dfdym": [0.3797, 0.3880, 0.3786, 0.3728, 0.3823],
    "dfm_v2": [0.3951, 0.3617, 0.4006, 0.3772, 0.3792],
}


def mean_sd(values, idx):
    a = np.asarray([values[i] for i in idx], dtype=float)
    return a.mean(), a.std(ddof=1)


def paired(a, b, idx):
    d = np.array([(a[i] - b[i]) * 100 for i in idx], dtype=float)
    return d, d.mean(), d.std(ddof=1), int((d > 0).sum())


print("=== Group summaries (valid runs) ===")
for name, values in (("baseline (4 valid)", M50["baseline"]),
                     ("DFFN+Mona (5 runs)", M50["dfm_v2"]),
                     ("DFFN+DyT+Mona (5 runs)", M50["dfdym"])):
    key = {"baseline (4 valid)": "baseline", "DFFN+Mona (5 runs)": "dfm_v2",
           "DFFN+DyT+Mona (5 runs)": "dfdym"}[name]
    idx = VALID if key == "baseline" else [0, 1, 2, 3, 4]
    m50, s50 = mean_sd(M50[key], idx)
    m95, s95 = mean_sd(M95[key], idx)
    print(f"{name:<26} mAP50 {m50:.4f} +/- {s50:.4f}   "
          f"mAP50-95 {m95:.4f} +/- {s95:.4f}")

print("\n=== Seed-matched paired differences vs baseline (seeds 0-3) ===")
for metric, table in (("mAP50", M50), ("mAP50-95", M95)):
    for model in ("dfdym", "dfm_v2"):
        d, mean, sd, pos = paired(table[model], table["baseline"], VALID)
        print(f"{model:<7} {metric:<9} deltas(pp)="
              f"{'/'.join(f'{x:+.2f}' for x in d)}  mean={mean:+.2f} "
              f"SD={sd:.2f}  positive={pos}/4")
