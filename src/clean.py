"""Step 1: cleaning + genre handling. Produces BOTH exploded and primary-genre tables."""
import pandas as pd
import config as C

def load_raw() -> pd.DataFrame:
    df = pd.read_csv(C.RAW_FILE)
    df = df.rename(columns=dict(C.COLUMN_MAP))
    need = ["title", "release_year", "genres", "avg_rating", "num_ratings"]
    missing = set(need) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns after mapping: {missing}. Fix COLUMN_MAP.")
    return df[need].copy()

def clean(df: pd.DataFrame):
    log = {"rows_raw": len(df)}

    # 1. exact dupes
    df = df.drop_duplicates()
    log["after_exact_dupes"] = len(df)
    # 2. same title+year, differing counts -> keep most-rated record
    df = (df.sort_values("num_ratings", ascending=False)
            .drop_duplicates(subset=["title", "release_year"], keep="first"))
    log["after_title_year_dupes"] = len(df)

    # 3. missing / invalid ratings: DROP, no imputation (imputing biases distribution & skew)
    log["missing_rating"] = int(df["avg_rating"].isna().sum())
    df = df.dropna(subset=["avg_rating"])
    lo, hi = C.RATING_RANGE
    bad = ~df["avg_rating"].between(lo, hi)
    log["out_of_range_rating"] = int(bad.sum())
    df = df[~bad]

    # 4. year + votes
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
    log["missing_year"] = int(df["release_year"].isna().sum())
    df = df.dropna(subset=["release_year"]).astype({"release_year": int})
    df["num_ratings"] = pd.to_numeric(df["num_ratings"], errors="coerce").fillna(0)
    if C.MIN_VOTES:
        log["below_min_votes"] = int((df["num_ratings"] < C.MIN_VOTES).sum())
        df = df[df["num_ratings"] >= C.MIN_VOTES]

    # 5. genres: missing -> Unknown; strip/dedupe tokens
    df["genres"] = df["genres"].fillna("Unknown").astype(str)
    df["genre_list"] = df["genres"].apply(
        lambda s: list(dict.fromkeys(g.strip() for g in s.split(C.GENRE_SEP) if g.strip())) or ["Unknown"])
    df["primary_genre"] = df["genre_list"].str[0]   # NOTE: first-listed = assumption, see README
    df["n_genres"] = df["genre_list"].str.len()
    df = df.reset_index(drop=True)
    log["rows_clean"] = len(df)

    exploded = df.explode("genre_list").rename(columns={"genre_list": "genre"})
    exploded = exploded.drop(columns=["genres"]).reset_index(drop=True)
    movies = df.drop(columns=["genre_list"])
    log["rows_exploded"] = len(exploded)
    log["explode_inflation_x"] = round(len(exploded) / len(df), 3)
    return movies, exploded, log

def main():
    movies, exploded, log = clean(load_raw())
    C.PROC_DIR.mkdir(parents=True, exist_ok=True)
    movies.to_csv(C.PROC_DIR / "movies_clean.csv", index=False)
    exploded.to_csv(C.PROC_DIR / "movies_exploded.csv", index=False)
    C.TAB_DIR.mkdir(parents=True, exist_ok=True)
    pd.Series(log, name="value").to_csv(C.TAB_DIR / "cleaning_log.csv")
    print("cleaning log:", log)
    return movies, exploded, log

if __name__ == "__main__":
    main()
