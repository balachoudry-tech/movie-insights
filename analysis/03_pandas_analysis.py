import pandas as pd

from sqlalchemy import text

from utils.db_connection import get_engine


def load_data(engine):
    """
    Load cleaned PostgreSQL tables into
    Pandas DataFrames.
    """

    tables = [
        "movies",
        "genres",
        "movie_genres",
        "cast",
        "crew",
        "movie_keywords"
    ]

    datasets = {}

    with engine.connect() as connection:

        for table in tables:

            query = text(f'SELECT * FROM "{table}"')

            datasets[table] = pd.read_sql_query(
                query,
                connection
            )

    return datasets


def question_1(datasets):
    """
    Find the total number of unique entities.
    """

    result = pd.DataFrame({

        "entity": [
            "Movies",
            "Genres",
            "Cast members",
            "Crew members"
        ],

        "unique_count": [
            datasets["movies"]["movie_id"].nunique(),
            datasets["genres"]["genre_id"].nunique(),
            datasets["cast"]["person_id"].nunique(),
            datasets["crew"]["person_id"].nunique()
        ]
    })
    return result


def question_2(datasets):
    """
    Analyze missing and zero budget/revenue values.
    """

    movies = datasets["movies"].copy()

    result = pd.DataFrame({

        "column": [
            "budget",
            "revenue"
        ],

        "missing_values": [
            movies["budget"].isna().sum(),
            movies["revenue"].isna().sum()
        ],

        "zero_values": [
            (movies["budget"] == 0).sum(),
            (movies["revenue"] == 0).sum()
        ],

        "negative_values": [
            (movies["budget"] < 0).sum(),
            (movies["revenue"] < 0).sum()
        ],

        "total_records": [
            len(movies),
            len(movies)
        ]
    })

    return result

def question_3(datasets):
    """
    Calculate profit and ROI for movies
    with valid budget and revenue.
    """

    movies = datasets["movies"].copy()

    # Keep only valid financial records
    movies = movies[
        (movies["budget"] > 0)
        & (movies["revenue"] > 0)
    ].copy()

    # Calculate profit
    movies["profit"] = (
        movies["revenue"] - movies["budget"]
    )

    # Calculate ROI percentage
    movies["roi"] = (
        movies["profit"] / movies["budget"]
    ) * 100

    return movies[
        [
            "title",
            "budget",
            "revenue",
            "profit",
            "roi"
        ]
    ]

def question_4(datasets):
    """
    Find the top 15 movies by ROI.

    Only include movies with a minimum
    budget of 1 million USD.
    """

    movies = question_3(datasets)

    # Apply minimum budget condition
    movies = movies[
        movies["budget"] >= 1_000_000
    ]

    # Sort by ROI in descending order
    movies = movies.sort_values(
        by="roi",
        ascending=False
    )

    return movies.head(15)

def question_5(datasets):
    """
    Analyze yearly movie production.
    """

    movies = datasets["movies"].copy()

    # Convert release date to datetime
    movies["release_date"] = pd.to_datetime(
        movies["release_date"],
        errors="coerce"
    )

    # Extract release year
    movies["release_year"] = (
        movies["release_date"].dt.year
    )

    # Count movies released each year
    yearly_movies = (
        movies.groupby("release_year")
        .size()
        .reset_index(name="movie_count")
        .sort_values("release_year")
    )

    return yearly_movies    

def question_6(datasets):
    """
    Identify runtime outliers using IQR.
    """

    movies = datasets["movies"].copy()

    # Remove missing and invalid runtimes
    movies = movies[
        movies["runtime"] > 0
    ].copy()

    # Calculate quartiles
    q1 = movies["runtime"].quantile(0.25)

    q3 = movies["runtime"].quantile(0.75)

    # Calculate Interquartile Range
    iqr = q3 - q1

    # Calculate outlier boundaries
    lower_bound = q1 - 1.5 * iqr

    upper_bound = q3 + 1.5 * iqr

    # Identify outliers
    outliers = movies[
        (movies["runtime"] < lower_bound)
        | (movies["runtime"] > upper_bound)
    ]

    print(f"Q1: {q1}")
    print(f"Q3: {q3}")
    print(f"IQR: {iqr}")
    print(f"Lower bound: {lower_bound}")
    print(f"Upper bound: {upper_bound}")
    print(f"Total outliers: {len(outliers)}")

    return outliers[
        ["title", "runtime"]
    ].sort_values("runtime")

def question_7(datasets):
    """
    Calculate average popularity
    by primary genre.
    """

    movies = datasets["movies"].copy()

    genres = datasets["genres"].copy()

    # Read original CSV to preserve genre order
    movie_genres = pd.read_csv(
        "data/movie_genres.csv"
    )

    # Keep the first listed genre per movie
    primary_genres = movie_genres.drop_duplicates(
        subset="movie_id",
        keep="first"
    )

    # Join movies with primary genres
    result = movies.merge(
        primary_genres,
        on="movie_id",
        how="inner"
    )

    # Join genre names
    result = result.merge(
        genres,
        on="genre_id",
        how="inner"
    )

    # Calculate average popularity
    result = (
        result.groupby("genre_name")["popularity"]
        .agg(["mean", "count"])
        .reset_index()
        .rename(
            columns={
                "mean": "avg_popularity",
                "count": "movie_count"
            }
        )
        .sort_values(
            "avg_popularity",
            ascending=False
        )
    )

    return result

def question_8(datasets):
    """
    Find top 10 actors and their
    average movie ratings.
    """

    cast = datasets["cast"].copy()

    movies = datasets["movies"].copy()

    # Avoid duplicate actor-movie records
    cast = cast.drop_duplicates(
        subset=["person_id", "movie_id"]
    )

    # Join actors with movie ratings
    result = cast.merge(
        movies[
            ["movie_id", "vote_average"]
        ],
        on="movie_id",
        how="inner"
    )

    # Calculate movie count and average rating
    result = (
        result.groupby(
            ["person_id", "actor_name"]
        )
        .agg(
            movie_count=("movie_id", "nunique"),
            avg_rating=("vote_average", "mean")
        )
        .reset_index()
        .sort_values(
            "movie_count",
            ascending=False
        )
        .head(10)
    )

    return result[
        [
            "actor_name",
            "movie_count",
            "avg_rating"
        ]
    ]
def question_9(datasets):
    """
    Identify repeated movie titles
    and their release years.
    """

    movies = datasets["movies"].copy()

    # Convert release date to datetime
    movies["release_date"] = pd.to_datetime(
        movies["release_date"],
        errors="coerce"
    )

    # Extract release year
    movies["release_year"] = (
        movies["release_date"].dt.year
    )

    # Identify titles appearing more than once
    repeated_movies = movies[
        movies.duplicated(
            subset=["title"],
            keep=False
        )
    ].copy()

    # Sort by title and year
    repeated_movies = repeated_movies.sort_values(
        ["title", "release_year"]
    )

    return repeated_movies[
        [
            "movie_id",
            "title",
            "release_year"
        ]
    ]

def question_10(datasets):
    """
    Identify popularity and vote count
    anomalies using IQR.
    """

    movies = datasets["movies"].copy()

    summary = []

    anomalies = {}

    for column in [
        "popularity",
        "vote_count"
    ]:

        q1 = movies[column].quantile(0.25)

        q3 = movies[column].quantile(0.75)

        iqr = q3 - q1

        upper_bound = q3 + 1.5 * iqr

        outliers = movies[
            movies[column] > upper_bound
        ].copy()

        summary.append({
            "metric": column,
            "q1": q1,
            "q3": q3,
            "upper_bound": upper_bound,
            "outlier_count": len(outliers)
        })

        anomalies[column] = outliers[
            ["title", column]
        ].sort_values(
            column,
            ascending=False
        )

    return pd.DataFrame(summary), anomalies


if __name__ == "__main__":

    engine = get_engine()

    try:

        datasets = load_data(engine)

        print("Question 1")
        print("-" * 50)

        result = question_1(datasets)

        print(result.to_string(index=False))

        print("\nQuestion 2")
        print("-" * 50)

        result = question_2(datasets)

        print(result.to_string(index=False))

        print("\nQuestion 3")
        print("-" * 50)

        result = question_3(datasets)

        print("Valid financial records:", len(result))

        print(
            result.head(10).to_string(
                index=False
            )
        )
        print("\nQuestion 4")
        print("-" * 50)

        result = question_4(datasets)

        print(
            result.to_string(
                index=False,
                float_format=lambda x: f"{x:,.2f}"
            )
        )

        print("\nQuestion 5")
        print("-" * 50)

        result = question_5(datasets)

        print(result.to_string(index=False))

        print("\nYear with highest movie production:")

        print(
            result.loc[
                result["movie_count"].idxmax()
            ].to_string()
        )
        print("\nQuestion 6")
        print("-" * 50)

        result = question_6(datasets)

        print(result.head(10).to_string(index=False))

        print("\nLongest runtime outliers:")

        print(result.tail(10).to_string(index=False))

        print("\nQuestion 7")
        print("-" * 50)

        result = question_7(datasets)

        print(
            result.to_string(
                index=False,
                float_format=lambda x: f"{x:.2f}"
            )
        )

        print("\nQuestion 8")
        print("-" * 50)

        result = question_8(datasets)

        print(
            result.to_string(
                index=False,
                float_format=lambda x: f"{x:.2f}"
            )
        )

        print("\nQuestion 9")
        print("-" * 50)

        result = question_9(datasets)

        print(
            "Total records with repeated titles:",
            len(result)
        )

        print(
            "Total distinct repeated titles:",
            result["title"].nunique()
        )

        print(result.to_string(index=False))  
        
        print("\nQuestion 10")
        print("-" * 50)

        summary, anomalies = question_10(datasets)

        print(summary.to_string(index=False))

        for metric, result in anomalies.items():

            print(f"\nTop anomalies for {metric}:")

            print(
                result.head(10).to_string(index=False)
            )  

    finally:

        engine.dispose()