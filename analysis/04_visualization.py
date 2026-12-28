import sys
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from sqlalchemy import text

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
    if "__file__" in globals()
    else Path.cwd()
)

sys.path.insert(0, str(PROJECT_ROOT))

from utils.db_connection import get_engine

OUTPUT_DIR = PROJECT_ROOT / "outputs" / "charts"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", palette="deep")


def load_data():
    engine = get_engine()

    movies = pd.read_sql("SELECT * FROM movies", engine)
    genres = pd.read_sql("SELECT * FROM genres", engine)
    movie_genres = pd.read_sql(
        "SELECT * FROM movie_genres", engine
    )
    cast = pd.read_sql('SELECT * FROM "cast"', engine)

    return movies, genres, movie_genres, cast


def save_chart(filename, title, insight):
    plt.title(title)
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / f"{filename}.png",
        dpi=150,
        bbox_inches="tight",
    )

    plt.show()
    plt.close()

    print(f"Insight: {insight}\n")


def plot_bar(data, title, xlabel, ylabel, filename, insight):
    plt.figure(figsize=(11, 6))

    sns.barplot(
        x=data.index,
        y=data.values,
        color="steelblue",
    )

    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.xticks(rotation=45, ha="right")

    save_chart(filename, title, insight)


def run_visualizations():
    movies, genres, movie_genres, cast = load_data()

    movies["release_date"] = pd.to_datetime(
        movies["release_date"], errors="coerce"
    )
    movies["release_year"] = movies["release_date"].dt.year

    financial = movies[
        (movies["budget"] > 0) & (movies["revenue"] > 0)
    ].copy()

    financial["profit"] = (
        financial["revenue"] - financial["budget"]
    )
    financial["roi"] = (
        financial["profit"] / financial["budget"] * 100
    )

    genre_movies = (
        movie_genres
        .drop_duplicates(["movie_id", "genre_id"])
        .merge(genres, on="genre_id")
        .merge(movies, on="movie_id")
    )

    # Chart 1: Movie releases by year
    yearly = (
        movies["release_year"]
        .dropna()
        .value_counts()
        .sort_index()
    )

    plt.figure(figsize=(12, 6))
    plt.plot(yearly.index, yearly.values, marker="o", markersize=3)
    plt.xlabel("Release year")
    plt.ylabel("Number of movies")
    save_chart(
        "01_movies_by_year",
        "Movie Releases by Year",
        f"{int(yearly.idxmax())} had the highest movie output "
        f"with {yearly.max()} movies.",
    )

    # Chart 2: Movies by genre
    genre_count = (
        genre_movies.groupby("genre_name")["movie_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    plot_bar(
        genre_count,
        "Movies by Genre",
        "Genre",
        "Number of movies",
        "02_movies_by_genre",
        f"{genre_count.index[0]} has the most movies "
        f"({genre_count.iloc[0]}). Movies can belong to multiple genres.",
    )

    # Chart 3: Average revenue by genre
    genre_revenue = (
        genre_movies[genre_movies["revenue"] > 0]
        .groupby("genre_name")["revenue"]
        .mean()
        .div(1_000_000)
        .sort_values(ascending=False)
    )

    plot_bar(
        genre_revenue,
        "Average Reported Revenue by Genre",
        "Genre",
        "Average reported revenue (USD millions)",
        "03_revenue_by_genre",
        f"{genre_revenue.index[0]} has the highest average "
        f"reported revenue (${genre_revenue.iloc[0]:.2f} million).",
    )

    # Chart 4: Top 10 movies by revenue
    top_revenue = (
        movies.nlargest(10, "revenue")
        .set_index("title")["revenue"]
        .div(1_000_000)
    )

    plot_bar(
        top_revenue,
        "Top 10 Movies by Revenue",
        "Movie",
        "Revenue (USD millions)",
        "04_top_revenue",
        f"{top_revenue.index[0]} leads with "
        f"${top_revenue.iloc[0]:,.2f} million in revenue.",
    )

    # Chart 5: Top 10 movies by profit
    top_profit = (
        financial.nlargest(10, "profit")
        .set_index("title")["profit"]
        .div(1_000_000)
    )

    plot_bar(
        top_profit,
        "Top 10 Movies by Profit",
        "Movie",
        "Profit (USD millions)",
        "05_top_profit",
        f"{top_profit.index[0]} has the highest estimated profit "
        f"(${top_profit.iloc[0]:,.2f} million).",
    )

    # Chart 6: Top 10 movies by ROI
    top_roi = (
        financial[financial["budget"] >= 1_000_000]
        .nlargest(10, "roi")
        .set_index("title")["roi"]
    )

    plot_bar(
        top_roi,
        "Top 10 Movies by ROI (Budget ≥ $1 Million)",
        "Movie",
        "ROI (%)",
        "06_top_roi",
        f"{top_roi.index[0]} has the highest ROI "
        f"({top_roi.iloc[0]:,.2f}%).",
    )

    # Chart 7: Budget vs revenue
    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        data=financial,
        x="budget",
        y="revenue",
        alpha=0.5,
    )
    plt.xlabel("Budget (USD)")
    plt.ylabel("Revenue (USD)")
    save_chart(
        "07_budget_vs_revenue",
        "Budget vs Revenue",
        "Higher-budget movies can generate high revenue, but "
        "a large budget does not guarantee success.",
    )

    # Chart 8: Runtime distribution
    runtime = movies["runtime"].dropna()
    runtime = runtime[runtime > 0]

    plt.figure(figsize=(10, 6))
    sns.histplot(runtime, bins=30, kde=True)
    plt.xlabel("Runtime (minutes)")
    plt.ylabel("Number of movies")
    save_chart(
        "08_runtime_distribution",
        "Movie Runtime Distribution",
        f"The median runtime is {runtime.median():.0f} minutes.",
    )

    # Chart 9: Popularity by primary genre
    primary = (
        movie_genres.drop_duplicates("movie_id", keep="first")
        .merge(genres, on="genre_id")
        .merge(movies, on="movie_id")
    )

    genre_popularity = (
        primary.groupby("genre_name")["popularity"]
        .mean()
        .sort_values(ascending=False)
    )

    plot_bar(
        genre_popularity,
        "Average Popularity by Primary Genre",
        "Primary genre",
        "Average popularity",
        "09_genre_popularity",
        f"{genre_popularity.index[0]} has the highest average "
        f"popularity ({genre_popularity.iloc[0]:.2f}).",
    )

    # Chart 10: Top 10 actors by movie count
    actor_counts = (
        cast.groupby("actor_name")["movie_id"]
        .nunique()
        .nlargest(10)
    )

    plot_bar(
        actor_counts,
        "Top 10 Actors by Movie Count",
        "Actor",
        "Number of movies",
        "10_top_actors",
        f"{actor_counts.index[0]} appears in the most movies "
        f"({actor_counts.iloc[0]}).",
    )

    # Chart 11: Popularity vs vote count
    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        data=movies,
        x="popularity",
        y="vote_count",
        alpha=0.5,
    )
    plt.xlabel("Popularity")
    plt.ylabel("Vote count")
    save_chart(
        "11_popularity_vs_votes",
        "Popularity vs Vote Count",
        "The scatter plot helps identify popular movies and "
        "unusual voting patterns.",
    )

    # Chart 12: Correlation heatmap
    columns = [
        "budget",
        "revenue",
        "popularity",
        "vote_average",
        "vote_count",
        "runtime",
    ]

    correlation = movies[columns].corr()

    plt.figure(figsize=(10, 7))
    sns.heatmap(
        correlation,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
    )
    save_chart(
        "12_correlation_heatmap",
        "Movie Metrics Correlation Heatmap",
        "The heatmap shows linear relationships between movie "
        "metrics; correlation does not imply causation.",
    )


if __name__ == "__main__":
    run_visualizations()