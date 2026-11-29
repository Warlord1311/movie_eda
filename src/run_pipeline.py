"""Run all: clean -> genre -> temporal -> fill insights. Usage: python src/run_pipeline.py [--sample]"""
import sys, json
import config as C
import clean, genre_analysis, temporal_analysis

def main():
    if "--sample" in sys.argv or not C.RAW_FILE.exists():
        import generate_sample_data; generate_sample_data.main()
        print("!! USING SYNTHETIC DATA - results are illustrative only !!")
    movies, ex, log = clean.main()
    gs = genre_analysis.run(movies, ex)
    t = temporal_analysis.run(movies)

    vals = {"top_genre_by_volume": gs.index[0], "top_genre_by_median_rating": gs["median"].idxmax(),
            "correlation_value": round(t["pearson_r"], 3), "spearman_rho": round(t["spearman_rho"], 3),
            "trend_direction": t["trend_direction"], "slope_per_year": round(t["slope_per_year"], 5),
            "most_skewed_genre": gs["skew"].abs().idxmax(), "widest_spread_genre": gs["iqr"].idxmax(),
            "most_outliers_genre": gs["pct_outliers"].idxmax()}
    (C.TAB_DIR / "insights_values.json").write_text(json.dumps(vals, indent=2, default=str))
    md = f"""# Filled insights (auto-generated)
- [top genre] by volume: **{vals['top_genre_by_volume']}**; highest median rating: **{vals['top_genre_by_median_rating']}**
- [correlation value] year vs rating: Pearson **{vals['correlation_value']}**, Spearman **{vals['spearman_rho']}**
- [trend direction]: **{vals['trend_direction']}** ({vals['slope_per_year']} rating pts/yr)
- Most skewed: {vals['most_skewed_genre']} | widest IQR: {vals['widest_spread_genre']} | most outliers: {vals['most_outliers_genre']}
"""
    (C.TAB_DIR / "insights_filled.md").write_text(md); print(md)

if __name__ == "__main__":
    main()
