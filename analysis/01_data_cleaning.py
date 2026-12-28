# %% [markdown]
# # TMDB Movie Data Cleaning
#
# The objective of this notebook is to clean the movie datasets
# and load them into PostgreSQL for further analysis.

# %%
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
    if "__file__" in globals()
    else Path.cwd()
)
sys.path.insert(0, str(PROJECT_ROOT))

from utils.db_connection import get_engine

DATA_DIR = PROJECT_ROOT / "data"

# %% [markdown]
# ## 1. Load the datasets

# %%
movies = pd.read_csv(DATA_DIR / "movies.csv")
genres = pd.read_csv(DATA_DIR / "genres.csv")
movie_genres = pd.read_csv(DATA_DIR / "movie_genres.csv")
cast = pd.read_csv(DATA_DIR / "cast.csv")
crew = pd.read_csv(DATA_DIR / "crew.csv")
movie_keywords = pd.read_csv(DATA_DIR / "movie_keywords.csv")

datasets = {
    "movies": movies,
    "genres": genres,
    "movie_genres": movie_genres,
    "cast": cast,
    "crew": crew,
    "movie_keywords": movie_keywords
}

# %%
for name, df in datasets.items():
    print(f"{name}: {df.shape}")

# %% [markdown]
# ## 2. Check missing values and duplicates

# %%
for name, df in datasets.items():
    print(f"\n{name}")
    print("Missing values:", df.isnull().sum().sum())
    print("Duplicate records:", df.duplicated().sum())

# %%
for name, df in datasets.items():
    print(f"\n{name}")
    print(df.isnull().sum())

# %% [markdown]
# ## 3. Remove duplicate records

# %%
for name, df in datasets.items():
    before = len(df)

    df = df.drop_duplicates().reset_index(drop=True)
    datasets[name] = df

    print(f"{name}: Removed {before - len(df)} duplicates")

# %% [markdown]
# ## 4. Convert data types

# %%
movies["release_date"] = pd.to_datetime(
    movies["release_date"],
    errors="coerce"
)

print(movies.dtypes)

# %%
print("Invalid release dates:",
      movies["release_date"].isna().sum())

# %% [markdown]
# ## 5. Validate table relationships

# %%
movie_ids = movies["movie_id"]
genre_ids = genres["genre_id"]

print("Invalid movie references in cast:",
      (~cast["movie_id"].isin(movie_ids)).sum())

print("Invalid movie references in crew:",
      (~crew["movie_id"].isin(movie_ids)).sum())

print("Invalid movie references in keywords:",
      (~movie_keywords["movie_id"].isin(movie_ids)).sum())

print("Invalid movie references in genres:",
      (~movie_genres["movie_id"].isin(movie_ids)).sum())

print("Invalid genre references:",
      (~movie_genres["genre_id"].isin(genre_ids)).sum())

# %% [markdown]
# ## 6. Review budget and revenue values
#
# Zero budget and revenue values are treated as unknown during
# financial analysis. They are retained in the database to preserve
# the original information.

# %%
print("Movies with zero budget:",
      (movies["budget"] == 0).sum())

print("Movies with zero revenue:",
      (movies["revenue"] == 0).sum())

# %% [markdown]
# ## 7. Create PostgreSQL tables

# %%
engine = get_engine()

schema_path = PROJECT_ROOT / "database" / "schema.sql"

with open(schema_path, "r") as file:
    schema_sql = file.read()

with engine.begin() as connection:
    for statement in schema_sql.split(";"):
        if statement.strip():
            connection.execute(text(statement))

print("PostgreSQL tables created successfully")

# %% [markdown]
# ## 8. Load cleaned data into PostgreSQL
#
# The tables are cleared before loading so that the script can
# be executed again without inserting duplicate records.

# %%
with engine.begin() as connection:
    connection.execute(
        text("""
            TRUNCATE TABLE movies, genres, movie_genres,
            "cast", crew, movie_keywords
        """)
    )

    for name, df in datasets.items():
        df.to_sql(
            name=name,
            con=connection,
            if_exists="append",
            index=False,
            chunksize=1000
        )

        print(f"{name}: {len(df)} records loaded")

# %% [markdown]
# ## 9. Verify database row counts

# %%
with engine.connect() as connection:
    for name in datasets:
        result = connection.execute(
            text(f'SELECT COUNT(*) FROM "{name}"')
        )

        print(f"{name}: {result.scalar()} records")

engine.dispose()

# %% [markdown]
# ## Conclusion
#
# The six datasets have been cleaned and loaded into PostgreSQL.
# Exact duplicate records were removed, missing values were
# reviewed, and table relationships were validated.
# The cleaned database can now be used for SQL and Pandas analysis.