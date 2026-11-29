"""Step 3: release year vs rating."""
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
import config as C

def run(movies: pd.DataFrame) -> dict:
    C.FIG_DIR.mkdir(parents=True, exist_ok=True); C.TAB_DIR.mkdir(parents=True, exist_ok=True)
    x, y = movies["release_year"], movies["avg_rating"]
    pr, pp = stats.pearsonr(x, y); sr, sp = stats.spearmanr(x, y)

    yearly = movies.groupby("release_year").agg(mean_rating=("avg_rating", "mean"),
                                                median_rating=("avg_rating", "median"),
                                                n=("avg_rating", "size")).reset_index()
    yearly.to_csv(C.TAB_DIR / "yearly_ratings.csv", index=False)
    yr_ok = yearly[yearly.n >= 5]                       # drop thin years from trend fit
    lr = stats.linregress(yr_ok.release_year, yr_ok.mean_rating)

    dec = (movies.assign(decade=(movies.release_year // 10) * 10)
                 .groupby("decade")["avg_rating"].agg(["mean", "median", "std", "size"]).round(3))
    dec.to_csv(C.TAB_DIR / "decade_ratings.csv")

    fig, ax = plt.subplots(2, 1, figsize=(10, 8), sharex=True, gridspec_kw={"height_ratios": [3, 1]})
    ax[0].scatter(x, y, s=5, alpha=.12, label="movies")
    ax[0].plot(yearly.release_year, yearly.mean_rating, lw=1.2, label="yearly mean")
    ax[0].plot(yearly.release_year, yearly.mean_rating.rolling(5, center=True, min_periods=2).mean(),
               lw=2.2, label="5-yr rolling mean")
    ax[0].plot(yr_ok.release_year, lr.intercept + lr.slope * yr_ok.release_year, "k--",
               label=f"linear trend ({lr.slope:+.4f}/yr)")
    ax[0].set_ylabel("avg rating"); ax[0].legend()
    ax[0].set_title(f"Rating vs release year (Pearson r={pr:.3f}, Spearman rho={sr:.3f})")
    ax[1].bar(yearly.release_year, yearly.n); ax[1].set_ylabel("movies / yr"); ax[1].set_xlabel("release year")
    fig.tight_layout(); fig.savefig(C.FIG_DIR / "04_temporal_trend.png", dpi=150); plt.close(fig)

    direction = "flat / no significant trend" if lr.pvalue > 0.05 else ("upward" if lr.slope > 0 else "downward")
    return {"pearson_r": pr, "pearson_p": pp, "spearman_rho": sr, "spearman_p": sp,
            "slope_per_year": lr.slope, "slope_p": lr.pvalue, "trend_direction": direction,
            "year_min": int(x.min()), "year_max": int(x.max())}

if __name__ == "__main__":
    m = pd.read_csv(C.PROC_DIR / "movies_clean.csv"); print(run(m))
