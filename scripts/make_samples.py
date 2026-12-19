"""Create data/sample_flows.csv: a few real raw flows per attack class (small enough for GitHub).
Streams the parquet in batches, so it works on a laptop.

Usage:  python scripts/make_samples.py path/to/NF-BoT-IoT-V2.parquet [per_class]
"""
import sys
import pandas as pd
import pyarrow.parquet as pq

src = sys.argv[1]
per_class = int(sys.argv[2]) if len(sys.argv) > 2 else 5

keep = []
for batch in pq.ParquetFile(src).iter_batches(batch_size=500_000):
    df = batch.to_pandas()
    for _, g in df.groupby("Attack"):
        keep.append(g.sample(n=min(50, len(g)), random_state=42))

pool = pd.concat(keep)
out = pd.concat([g.sample(n=min(per_class, len(g)), random_state=42)
                 for _, g in pool.groupby("Attack")])
out = out.sample(frac=1, random_state=42).reset_index(drop=True)
out.to_csv("data/sample_flows.csv", index=False)
print(out["Attack"].value_counts())
