import streamlit as st
import pandas as pd

from utils.db_connection import get_engine


st.set_page_config(
    page_title="Reel Insights",
    page_icon="🎬",
    layout="wide",
)


# --------------------------------------------------
# Database connection
# --------------------------------------------------

@st.cache_resource
def get_database_engine():
    return get_engine()


@st.cache_data
def load_table(table_name):
    allowed_tables = {
        "movies",
        "genres",
        "movie_genres",
        "cast",
    }

    if table_name not in allowed_tables:
        raise ValueError("Invalid table name")

    return pd.read_sql(
        f'SELECT * FROM "{table_name}"',
        get_database_engine(),
    )


# --------------------------------------------------
# Load data
# --------------------------------------------------

movies = load_table("movies")
genres = load_table("genres")
movie_genres = load_table("movie_genres")
cast = load_table("cast")

movies["release_date"] = pd.to_datetime(
    movies["release_date"],
    errors="coerce",
)

movies["release_year"] = movies["release_date"].dt.year

min_year = int(movies["release_year"].min())
max_year = int(movies["release_year"].max())


# --------------------------------------------------
# Persistent filters
# --------------------------------------------------

defaults = {
    "selected_genres": [],
    "year_range": (min_year, max_year),
    "min_rating": 0.0,
    "selected_language": "All",
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def get_filtered_movies():
    filtered = movies.copy()

    start_year, end_year = st.session_state.year_range

    filtered = filtered[
        filtered["release_year"].between(
            start_year,
            end_year,
        )
    ]

    filtered = filtered[
        filtered["vote_average"] >= st.session_state.min_rating
    ]

    if st.session_state.selected_language != "All":
        filtered = filtered[
            filtered["original_language"]
            == st.session_state.selected_language
        ]

    if st.session_state.selected_genres:
        selected_ids = genres.loc[
            genres["genre_name"].isin(
                st.session_state.selected_genres
            ),
            "genre_id",
        ]

        matching_movies = movie_genres.loc[
            movie_genres["genre_id"].isin(selected_ids),
            "movie_id",
        ]

        filtered = filtered[
            filtered["movie_id"].isin(matching_movies)
        ]

    return filtered


def get_filtered_genres(filtered_movies):
    return (
        movie_genres[
            movie_genres["movie_id"].isin(
                filtered_movies["movie_id"]
            )
        ]
        .merge(genres, on="genre_id")
    )


# --------------------------------------------------
# Saved SQL queries
# --------------------------------------------------

QUERIES = {
    "Q1 - Action movies after 2015": """
        SELECT m.title, m.release_date
        FROM movies m
        JOIN movie_genres mg ON m.movie_id = mg.movie_id
        JOIN genres g ON mg.genre_id = g.genre_id
        WHERE g.genre_name = 'Action'
          AND m.release_date >= '2016-01-01'
        ORDER BY m.release_date
    """,

    "Q2 - Top 10 highest-grossing movies": """
        WITH top_movies AS (
            SELECT movie_id, title, revenue
            FROM movies
            ORDER BY revenue DESC
            LIMIT 10
        )
        SELECT t.title, t.revenue,
               STRING_AGG(g.genre_name, ', ') AS genres
        FROM top_movies t
        JOIN movie_genres mg ON t.movie_id = mg.movie_id
        JOIN genres g ON mg.genre_id = g.genre_id
        GROUP BY t.movie_id, t.title, t.revenue
        ORDER BY t.revenue DESC
    """,

    "Q3 - Average budget and revenue by genre": """
    SELECT
        g.genre_name,
        ROUND(
            AVG(NULLIF(m.budget, 0)), 2
        ) AS average_budget,
        ROUND(
            AVG(NULLIF(m.revenue, 0)), 2
        ) AS average_revenue
    FROM movies m
    JOIN movie_genres mg
        ON m.movie_id = mg.movie_id
    JOIN genres g
        ON mg.genre_id = g.genre_id
    GROUP BY
        g.genre_id,
        g.genre_name
    ORDER BY average_revenue DESC NULLS LAST
""",

    "Q4 - Top 10 actors by movie count": """
        SELECT actor_name,
               COUNT(DISTINCT movie_id) AS movie_count
        FROM "cast"
        GROUP BY actor_name
        ORDER BY movie_count DESC
        LIMIT 10
    """,

    "Q5 - Directors with more than 3 movies": """
        SELECT person_name AS director,
               COUNT(DISTINCT movie_id) AS movie_count
        FROM crew
        WHERE job = 'Director'
        GROUP BY person_name
        HAVING COUNT(DISTINCT movie_id) > 3
        ORDER BY movie_count DESC
    """,

    "Q6 - Top 10 keywords": """
        SELECT keyword_name,
               COUNT(DISTINCT movie_id) AS movie_count
        FROM movie_keywords
        GROUP BY keyword_name
        ORDER BY movie_count DESC
        LIMIT 10
    """,

    "Q7 - Above-average budget and below-average revenue": """
        SELECT title, budget, revenue
        FROM movies
        WHERE budget > (SELECT AVG(budget) FROM movies)
          AND revenue < (SELECT AVG(revenue) FROM movies)
        ORDER BY budget DESC
    """,

    "Q8 - Actors in Christopher Nolan movies": """
        SELECT DISTINCT c.actor_name
        FROM "cast" c
        JOIN crew cr ON c.movie_id = cr.movie_id
        WHERE cr.person_name = 'Christopher Nolan'
          AND cr.job = 'Director'
        ORDER BY c.actor_name
    """,

    "Q9 - Highest-rated genre": """
        SELECT g.genre_name,
               COUNT(DISTINCT m.movie_id) AS movie_count,
               ROUND(AVG(m.vote_average)::numeric, 2)
                   AS average_rating
        FROM movies m
        JOIN movie_genres mg ON m.movie_id = mg.movie_id
        JOIN genres g ON mg.genre_id = g.genre_id
        GROUP BY g.genre_name
        HAVING COUNT(DISTINCT m.movie_id) >= 20
        ORDER BY average_rating DESC
        LIMIT 1
    """,

    "Q10 - Movies with the most keywords": """
        SELECT m.title,
               COUNT(DISTINCT mk.keyword_id) AS keyword_count
        FROM movies m
        JOIN movie_keywords mk ON m.movie_id = mk.movie_id
        GROUP BY m.movie_id, m.title
        ORDER BY keyword_count DESC
        LIMIT 10
    """,
}


# --------------------------------------------------
# Navigation
# --------------------------------------------------

st.sidebar.title("🎬 Reel Insights")

page = st.sidebar.radio(
    "Navigation",
    ["Filters", "Dashboard", "Query Explorer"],
)


# --------------------------------------------------
# PAGE 1: FILTERS
# --------------------------------------------------

if page == "Filters":

    st.title("🎬 Movie Filters")
    st.write("Customize your movie analysis.")

    st.multiselect(
        "Select genres",
        options=sorted(genres["genre_name"].tolist()),
        key="selected_genres",
    )

    st.slider(
        "Release year range",
        min_value=min_year,
        max_value=max_year,
        key="year_range",
    )

    st.slider(
        "Minimum rating",
        min_value=0.0,
        max_value=10.0,
        step=0.5,
        key="min_rating",
    )

    st.selectbox(
        "Original language",
        options=["All"] + sorted(
            movies["original_language"]
            .dropna()
            .unique()
            .tolist()
        ),
        key="selected_language",
    )

    filtered = get_filtered_movies()

    st.metric("Matching movies", f"{len(filtered):,}")

    st.dataframe(
        filtered[
            [
                "title",
                "release_year",
                "original_language",
                "vote_average",
                "revenue",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )


# --------------------------------------------------
# PAGE 2: DASHBOARD
# --------------------------------------------------

elif page == "Dashboard":

    st.title("📊 Movie Analytics Dashboard")

    filtered = get_filtered_movies()
    filtered_genres = get_filtered_genres(filtered)

    if filtered.empty:
        st.warning("No movies match the selected filters.")
        st.stop()

    filtered_cast = cast[
        cast["movie_id"].isin(filtered["movie_id"])
    ]

    total_genres = filtered_genres["genre_id"].nunique()
    total_actors = filtered_cast["person_id"].nunique()
    average_rating = filtered["vote_average"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Movies", f"{len(filtered):,}")
    col2.metric("Total Genres", total_genres)
    col3.metric("Total Actors", f"{total_actors:,}")
    col4.metric("Average Rating", f"{average_rating:.2f}")

    st.divider()

    # Top revenue movies
    st.subheader("Top 10 Movies by Revenue")

    revenue_data = (
        filtered[filtered["revenue"] > 0]
        .nlargest(10, "revenue")
        .set_index("title")["revenue"]
    )

    st.bar_chart(revenue_data)

    # Genre distribution
    st.subheader("Genre Distribution")

    genre_counts = (
        filtered_genres.groupby("genre_name")["movie_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    st.bar_chart(genre_counts)

    # Budget vs revenue
    st.subheader("Budget vs Revenue")

    financial = filtered[
        (filtered["budget"] > 0)
        & (filtered["revenue"] > 0)
    ]

    if not financial.empty:
        st.scatter_chart(
            financial,
            x="budget",
            y="revenue",
        )
    else:
        st.info("No valid financial records.")

    # Dynamic insight
    st.subheader("Insights")

    top_movie = filtered.loc[
        filtered["revenue"].idxmax()
    ]

    st.info(
        f"**{top_movie['title']}** is the highest-grossing "
        f"movie in this selection, with reported revenue "
        f"of ${top_movie['revenue']:,.0f}."
    )

    if not genre_counts.empty:
        st.info(
            f"**{genre_counts.index[0]}** is the most "
            f"represented genre, with "
            f"{genre_counts.iloc[0]} movies."
        )

    st.caption(
        "Movies may belong to multiple genres. "
        "Zero budget and revenue values are treated as "
        "unknown in financial visualizations."
    )


# --------------------------------------------------
# PAGE 3: QUERY EXPLORER
# --------------------------------------------------

elif page == "Query Explorer":

    st.title("🔍 SQL Query Explorer")

    selected_query = st.selectbox(
        "Select a saved SQL question",
        list(QUERIES.keys()),
    )

    sql = QUERIES[selected_query]

    with st.expander("View SQL query"):
        st.code(sql, language="sql")

    result = pd.read_sql(
        sql,
        get_database_engine(),
    )

    st.metric("Total results", len(result))

    st.dataframe(
        result,
        use_container_width=True,
        hide_index=True,
    )

    numeric_columns = result.select_dtypes(
        include="number"
    ).columns.tolist()

    if numeric_columns and not result.empty:

        label_column = result.columns[0]
        metric_column = st.selectbox(
            "Select metric to visualize",
            numeric_columns,
        )

        chart_data = (
            result.head(15)
            .set_index(label_column)[metric_column]
        )

        st.bar_chart(chart_data)

        top_row = result.sort_values(
            metric_column,
            ascending=False,
        ).iloc[0]

        st.info(
            f"Highest {metric_column.replace('_', ' ')}: "
            f"{top_row[label_column]} "
            f"({top_row[metric_column]:,.2f})."
        )

    else:
        st.info(
            "This query returns descriptive text results "
            "rather than numerical metrics."
        )