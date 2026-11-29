# EDA – Movie Ratings (Jan 2025)

Exploratory analysis of movie ratings by genre and release year. Focus: distribution shape (spread, skew, outliers), not averages alone.

## Structure
```
movie-ratings-eda/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/            # put movies.csv here
│   └── processed/      # movies_clean.csv, movies_exploded.csv (generated)
├── src/
│   ├── config.py               # paths, column map, thresholds
│   ├── generate_sample_data.py # synthetic data for dry-run ONLY
│   ├── clean.py                # step 1
│   ├── genre_analysis.py       # step 2
│   ├── temporal_analysis.py    # step 3
│   └── run_pipeline.py         # runs all + fills insight values
└── outputs/
    ├── figures/        # 01_genre_volume, 02_genre_histograms, 03_genre_boxplots, 04_temporal_trend
    └── tables/         # cleaning_log, genre_stats, genre_rank_explode_vs_primary, yearly/decade ratings, insights_*
```

## Run
```bash
pip install -r requirements.txt
# 1. drop real data at data/raw/movies.csv, edit COLUMN_MAP in src/config.py
python src/run_pipeline.py
# dry-run with synthetic data (results meaningless):
python src/run_pipeline.py --sample
```
**Expected schema** (one row per movie): `title, release_year, genres ("Action|Comedy"), avg_rating, num_ratings`.
If your file is user-level (userId, movieId, rating), aggregate to movie level first (mean rating + count).

## 1. Data cleaning decisions
| Issue | Handling | Why |
|---|---|---|
| Missing rating | Drop row | Imputing pulls values to center → distorts spread/skew |
| Out-of-range rating | Drop (`RATING_RANGE`) | Data-entry errors |
| Exact duplicates | `drop_duplicates()` | |
| Same title+year duplicates | Keep row w/ most ratings | Highest-evidence record |
| Low vote count | Drop `< MIN_VOTES` (default 50) | Averages from few votes are noise; tune/disable in config |
| Missing genre | Label `Unknown` | Keeps row for temporal analysis |
| Missing year | Drop | Needed for temporal step |

### Multi-genre: explode vs primary-genre
| | **Explode** (1 row per movie-genre) | **Primary genre** (first listed) |
|---|---|---|
| Pros | Uses all genre info; every genre gets fair sample; no arbitrary choice | Each movie counted once; totals add up; simple |
| Cons | Movie counted multiple times → genre groups overlap, inflated row count (`explode_inflation_x` in cleaning log), non-independent samples | "First listed" often alphabetical/arbitrary; hides hybrids (Sci-Fi/Horror → Sci-Fi only); under-counts secondary genres |
| Use for | Genre distributions, histograms, box plots | Volume sanity check, any stat needing independent rows |

**Decision:** explode for genre analysis; primary-genre kept for comparison. `genre_rank_explode_vs_primary.csv` shows rank shifts — large shifts = ranking sensitive to method. Temporal analysis uses movie-level data (no explosion → no double counting).

## 2. Genre analysis
- **Volume:** movie count + total ratings per genre (`01_genre_volume.png`).
- **Histograms:** top-N genres, density-normalized so unequal group sizes compare fairly; median line (`02`).
- **Box plots:** sorted by median, mean marked (`03`). Compare IQR (spread), mean-vs-median gap (skew), whiskers/fliers (outliers).
- **Stats table** (`genre_stats.csv`): n, mean, median, std, IQR, skew, kurtosis, outlier count/% (1.5×IQR rule), total/median votes.

## 3. Temporal analysis
- Pearson + Spearman (year vs rating, movie level).
- Yearly mean + 5-yr rolling mean + OLS trend line (years with <5 movies excluded from fit); volume subplot shows sample thinness (`04`).
- Decade summary in `decade_ratings.csv`.

## 4. Insights (fill after running real data; `outputs/tables/insights_filled.md` auto-computes values)
- Most-produced genre: **[top genre]** (also check highest-median genre – differs from volume).
- Release year vs avg rating correlation: **[correlation value]** (Pearson; check Spearman too).
- Trend over time: **[trend direction]**.
- Distribution notes: most skewed / widest-spread / outlier-heavy genres → see `genre_stats.csv`.

## 5. Limitations & caveats
- **Correlation ≠ causation.** Year–rating correlation doesn't show that movies got better/worse. Rater demographics, platform changes, and rating-inflation habits are confounders.
- **Unequal rating/vote counts across genres.** Genres differ in audience size and engagement; averages from small-vote titles are unstable. Compare medians + spread, not just means; check `median_votes`.
- **Recency bias.** New releases attract fewer, often enthusiast-skewed early ratings; rating behavior shifts over time.
- **Survivorship / selection bias.** Old movies in dataset are those still watched, rated, and preserved → classics over-represented, flops missing. Raters self-select.
- **Genre overlap.** Exploded rows are not independent; significance tests across genres would be invalid without adjustment.
- **Aggregated ratings.** Movie-level means hide per-user variance.
- **Min-votes filter** removes obscure titles by design → results describe "rated-enough" movies only.
- Snapshot = Jan 2025; 2024 releases are under-rated-in-count.
- Sample data generator is synthetic: never cite its outputs.
