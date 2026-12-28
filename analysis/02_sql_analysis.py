import pandas as pd

from sqlalchemy import text

from utils.db_connection import get_engine


def run_query(engine, query):
    """
    Execute a SQL query and return the result
    as a Pandas DataFrame.
    """

    with engine.connect() as connection:
        return pd.read_sql_query(
            text(query),
            connection
        )


# ============================================================
# Question 1
# Action movies released after 2015
# ============================================================

def question_1(engine):

    query = """
        SELECT
            m.title,
            m.release_date
        FROM movies m
        JOIN movie_genres mg
            ON m.movie_id = mg.movie_id
        JOIN genres g
            ON mg.genre_id = g.genre_id
        WHERE g.genre_name = 'Action'
            AND m.release_date >= DATE '2016-01-01'
        ORDER BY m.release_date;
    """

    return run_query(engine, query)


# ============================================================
# Question 2
# Top 10 highest-grossing movies with genres
# ============================================================

def question_2(engine):

    query = """
        WITH top_movies AS (
            SELECT
                movie_id,
                title,
                revenue
            FROM movies
            ORDER BY revenue DESC, movie_id
            LIMIT 10
        )
        SELECT
            m.title,
            m.revenue,
            STRING_AGG(
                g.genre_name,
                ', '
                ORDER BY g.genre_name
            ) AS genres
        FROM top_movies m
        LEFT JOIN movie_genres mg
            ON m.movie_id = mg.movie_id
        LEFT JOIN genres g
            ON mg.genre_id = g.genre_id
        GROUP BY
            m.movie_id,
            m.title,
            m.revenue
        ORDER BY m.revenue DESC, m.movie_id;
    """

    return run_query(engine, query)


# ============================================================
# Question 3
# Average budget and revenue for each genre
# ============================================================

def question_3(engine):

    query = """
        SELECT
            g.genre_name,
            ROUND(AVG(NULLIF(m.budget, 0))::numeric, 2)
                AS average_budget,
            ROUND(AVG(NULLIF(m.revenue, 0))::numeric, 2)
                AS average_revenue
        FROM movies m
        JOIN movie_genres mg
            ON m.movie_id = mg.movie_id
        JOIN genres g
            ON mg.genre_id = g.genre_id
        GROUP BY
            g.genre_id,
            g.genre_name
        ORDER BY average_revenue DESC NULLS LAST;
    """

    return run_query(engine, query)


# ============================================================
# Question 4
# Top 10 actors appearing in the most movies
# ============================================================

def question_4(engine):

    query = """
        SELECT
            person_id,
            actor_name,
            COUNT(DISTINCT movie_id) AS movie_count
        FROM "cast"
        GROUP BY
            person_id,
            actor_name
        ORDER BY movie_count DESC, actor_name
        LIMIT 10;
    """

    return run_query(engine, query)


# ============================================================
# Question 5
# Directors who directed more than 3 movies
# ============================================================

def question_5(engine):

    query = """
        SELECT
            person_id,
            person_name AS director_name,
            COUNT(DISTINCT movie_id) AS movie_count
        FROM crew
        WHERE job = 'Director'
        GROUP BY
            person_id,
            person_name
        HAVING COUNT(DISTINCT movie_id) > 3
        ORDER BY movie_count DESC, director_name;
    """

    return run_query(engine, query)


# ============================================================
# Question 6
# Top 10 most frequently used keywords
# ============================================================

def question_6(engine):

    query = """
        SELECT
            keyword_id,
            keyword_name,
            COUNT(DISTINCT movie_id) AS movie_count
        FROM movie_keywords
        GROUP BY
            keyword_id,
            keyword_name
        ORDER BY movie_count DESC, keyword_name
        LIMIT 10;
    """

    return run_query(engine, query)


# ============================================================
# Question 7
# Above-average budget but below-average revenue
# ============================================================

def question_7(engine):

    query = """
        SELECT
            title,
            budget,
            revenue
        FROM movies
        WHERE budget > (
            SELECT AVG(budget)
            FROM movies
        )
        AND revenue < (
            SELECT AVG(revenue)
            FROM movies
        )
        ORDER BY budget DESC;
    """

    return run_query(engine, query)


# ============================================================
# Question 8
# Actors who appeared in movies directed by
# Christopher Nolan
# ============================================================

def question_8(engine):

    query = """
        SELECT DISTINCT
            c.actor_name
        FROM "cast" c
        JOIN crew cr
            ON c.movie_id = cr.movie_id
        WHERE cr.job = 'Director'
            AND cr.person_name = 'Christopher Nolan'
        ORDER BY c.actor_name;
    """

    return run_query(engine, query)


# ============================================================
# Question 9
# Genre with highest average rating
# Minimum 20 movies
# ============================================================

def question_9(engine):

    query = """
        SELECT
            g.genre_name,
            COUNT(DISTINCT m.movie_id) AS movie_count,
            ROUND(AVG(m.vote_average)::numeric, 2)
                AS average_rating
        FROM movies m
        JOIN movie_genres mg
            ON m.movie_id = mg.movie_id
        JOIN genres g
            ON mg.genre_id = g.genre_id
        GROUP BY
            g.genre_id,
            g.genre_name
        HAVING COUNT(DISTINCT m.movie_id) >= 20
        ORDER BY average_rating DESC
        LIMIT 1;
    """

    return run_query(engine, query)


# ============================================================
# Question 10
# Top 10 movies with the most keywords
# ============================================================

def question_10(engine):

    query = """
        SELECT
            m.title,
            COUNT(DISTINCT mk.keyword_id) AS keyword_count
        FROM movies m
        JOIN movie_keywords mk
            ON m.movie_id = mk.movie_id
        GROUP BY
            m.movie_id,
            m.title
        ORDER BY keyword_count DESC, m.title
        LIMIT 10;
    """

    return run_query(engine, query)


# ============================================================
# Main execution
# ============================================================

if __name__ == "__main__":

    engine = get_engine()

    questions = {
        1: question_1,
        2: question_2,
        3: question_3,
        4: question_4,
        5: question_5,
        6: question_6,
        7: question_7,
        8: question_8,
        9: question_9,
        10: question_10
    }

    try:
        for number, function in questions.items():

            print(f"\nQuestion {number}")
            print("-" * 80)

            result = function(engine)

            print(f"Total results: {len(result)}")

            print(result.to_string(index=False))

    finally:
        engine.dispose()