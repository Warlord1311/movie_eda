"""Synthetic stand-in so pipeline runs w/o real data. NOT real ratings."""
import numpy as np, pandas as pd
from config import RAW_FILE, SEED

def main(n=4000):
    rng = np.random.default_rng(SEED)
    base = {"Drama": 6.6, "Documentary": 7.2, "Animation": 6.7, "Comedy": 6.1, "Action": 5.9,
            "Thriller": 6.0, "Horror": 5.2, "Romance": 6.3, "Sci-Fi": 5.8, "Crime": 6.4,
            "Adventure": 6.2, "Family": 6.0, "Mystery": 6.2, "Fantasy": 6.0, "War": 6.8}
    gl = list(base); p = np.array([22, 5, 4, 18, 11, 9, 7, 8, 5, 6, 5, 3, 3, 3, 1], float); p /= p.sum()
    rows = []
    for i in range(n):
        k = rng.choice([1, 2, 3], p=[.35, .45, .20])
        g = list(rng.choice(gl, size=k, replace=False, p=p))
        yr = int(np.clip(rng.gamma(9, 4.2) + 1930, 1930, 2024))
        r = np.mean([base[x] for x in g]) + rng.normal(0, 1.0) - 0.006 * (yr - 1990)
        rows.append({"title": f"Movie {i}", "release_year": yr, "genres": "|".join(g),
                     "avg_rating": round(float(np.clip(r, 1, 9.9)), 1),
                     "num_ratings": int(rng.lognormal(7, 1.6))})
    df = pd.DataFrame(rows)
    df.loc[rng.choice(n, 120, replace=False), "avg_rating"] = np.nan
    df.loc[rng.choice(n, 40, replace=False), "genres"] = np.nan
    df = pd.concat([df, df.sample(60, random_state=SEED)], ignore_index=True)  # dupes
    RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_FILE, index=False)
    print(f"wrote {len(df)} synthetic rows -> {RAW_FILE}")

if __name__ == "__main__":
    main()
