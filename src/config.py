"""Central config. Edit COLUMN_MAP to match your Jan 2025 dataset."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "movies.csv"
PROC_DIR = ROOT / "data" / "processed"
FIG_DIR = ROOT / "outputs" / "figures"
TAB_DIR = ROOT / "outputs" / "tables"

# source column -> standard name. Standard: title, release_year, genres, avg_rating, num_ratings
COLUMN_MAP = {
    "title": "title",
    "release_year": "release_year",
    "genres": "genres",          # pipe-separated: "Action|Comedy"
    "avg_rating": "avg_rating",
    "num_ratings": "num_ratings",
}
GENRE_SEP = "|"
RATING_RANGE = (0.0, 10.0)   # valid scale; rows outside -> dropped
MIN_VOTES = 50               # drop low-vote titles (noisy averages); set 0 to disable
TOP_N_GENRES = 12            # genres shown in histograms/boxplots
MIN_GENRE_N = 30             # min movies for a genre to get stats
SEED = 42
