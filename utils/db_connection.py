import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL

load_dotenv()


def get_engine():
    """
    Create and return a PostgreSQL database connection.
    """

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 5432)),
        database=os.getenv("DB_NAME")
    )

    engine = create_engine(database_url)

    return engine


def test_connection():
    """
    Verify whether PostgreSQL is connected successfully.
    """

    from sqlalchemy import text

    engine = get_engine()

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database()")
            )

            print("Database connected successfully")
            print("Database:", result.scalar())

    except Exception as error:
        print("Database connection failed")
        print(error)

    finally:
        engine.dispose()


if __name__ == "__main__":
    test_connection()