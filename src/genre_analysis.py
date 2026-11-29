"""Step 2: genre volume, histograms, box plots, distribution stats."""
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import config as C

def genre_stats(ex: pd.DataFrame) -> pd.DataFrame:
    rows = {}
    for g, grp in ex.groupby("genre"):
        s = grp["avg_rating"]
        q1, q3 = s.quantile([.25, .75]); iqr = q3 - q1
        out = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())
        rows[g] = {"n_movies": len(s), "mean": s.mean(), "median": s.median(), "std": s.std(),
                   "iqr": iqr, "skew": stats.skew(s), "kurtosis": stats.kurtosis(s),
                   "n_outliers": out, "pct_outliers": 100 * out / len(s),
                   "total_votes": grp["num_ratings"].sum(), "median_votes": grp["num_ratings"].median()}
    g = pd.DataFrame.from_dict(rows, orient="index")
    g = g[g["n_movies"] >= C.MIN_GENRE_N].sort_values("n_movies", ascending=False)
    g["volume_rank"] = range(1, len(g) + 1)
    return g.round(3)

def plot_volume(gs):
    d = gs.head(C.TOP_N_GENRES).iloc[::-1]
    fig, ax = plt.subplots(1, 2, figsize=(12, 5))
    ax[0].barh(d.index, d["n_movies"]); ax[0].set_title("Movie count by genre (exploded)")
    ax[1].barh(d.index, d["total_votes"]); ax[1].set_title("Total ratings by genre")
    ax[1].set_yticklabels([])
    fig.tight_layout(); fig.savefig(C.FIG_DIR / "01_genre_volume.png", dpi=150); plt.close(fig)

def plot_hists(ex, gs):
    top = list(gs.head(C.TOP_N_GENRES).index)
    cols = 4; rows = int(np.ceil(len(top) / cols))
    lo, hi = C.RATING_RANGE
    bins = np.linspace(lo, hi, 21)
    fig, axs = plt.subplots(rows, cols, figsize=(4 * cols, 3 * rows), sharex=True)
    for ax, g in zip(axs.ravel(), top):
        s = ex.loc[ex.genre == g, "avg_rating"]
        ax.hist(s, bins=bins, density=True, alpha=.8)
        ax.axvline(s.median(), ls="--", c="k", lw=1)
        ax.set_title(f"{g} (n={len(s)}, skew={stats.skew(s):.2f})", fontsize=9)
    for ax in axs.ravel()[len(top):]: ax.axis("off")
    fig.suptitle("Rating distribution by genre (density; dashed = median)")
    fig.tight_layout(); fig.savefig(C.FIG_DIR / "02_genre_histograms.png", dpi=150); plt.close(fig)

def plot_box(ex, gs):
    top = list(gs.head(C.TOP_N_GENRES).index)
    order = ex[ex.genre.isin(top)].groupby("genre")["avg_rating"].median().sort_values().index
    data = [ex.loc[ex.genre == g, "avg_rating"] for g in order]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.boxplot(data, vert=False, showmeans=True, flierprops={"markersize": 3})
    ax.set_yticks(range(1, len(order) + 1)); ax.set_yticklabels(list(order))
    ax.set_xlabel("avg rating"); ax.set_title("Rating spread by genre (sorted by median; triangle = mean)")
    fig.tight_layout(); fig.savefig(C.FIG_DIR / "03_genre_boxplots.png", dpi=150); plt.close(fig)

def compare_explode_vs_primary(movies, ex):
    a = ex.groupby("genre").size().rename("n_exploded")
    b = movies.groupby("primary_genre").size().rename("n_primary")
    t = pd.concat([a, b], axis=1).fillna(0).astype(int)
    t["rank_exploded"] = t["n_exploded"].rank(ascending=False, method="min").astype(int)
    t["rank_primary"] = t["n_primary"].rank(ascending=False, method="min").astype(int)
    t["rank_shift"] = t["rank_primary"] - t["rank_exploded"]
    return t.sort_values("n_exploded", ascending=False)

def run(movies, ex):
    C.FIG_DIR.mkdir(parents=True, exist_ok=True); C.TAB_DIR.mkdir(parents=True, exist_ok=True)
    gs = genre_stats(ex)
    gs.to_csv(C.TAB_DIR / "genre_stats.csv")
    compare_explode_vs_primary(movies, ex).to_csv(C.TAB_DIR / "genre_rank_explode_vs_primary.csv")
    plot_volume(gs); plot_hists(ex, gs); plot_box(ex, gs)
    return gs

if __name__ == "__main__":
    m = pd.read_csv(C.PROC_DIR / "movies_clean.csv"); e = pd.read_csv(C.PROC_DIR / "movies_exploded.csv")
    print(run(m, e).head(C.TOP_N_GENRES))
