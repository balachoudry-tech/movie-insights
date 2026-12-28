CREATE TABLE IF NOT EXISTS movies (
    movie_id INTEGER PRIMARY KEY,
    title TEXT,
    original_language VARCHAR(10),
    release_date DATE,
    runtime INTEGER,
    budget NUMERIC(15, 2),
    revenue NUMERIC(15, 2),
    popularity NUMERIC(12, 4),
    vote_average NUMERIC(4, 3),
    vote_count INTEGER,
    status VARCHAR(50),
    overview TEXT
);

CREATE TABLE IF NOT EXISTS genres (
    genre_id INTEGER PRIMARY KEY,
    genre_name VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS movie_genres (
    movie_id INTEGER REFERENCES movies(movie_id),
    genre_id INTEGER REFERENCES genres(genre_id),
    PRIMARY KEY (movie_id, genre_id)
);

CREATE TABLE IF NOT EXISTS "cast" (
    cast_row_id INTEGER PRIMARY KEY,
    movie_id INTEGER REFERENCES movies(movie_id),
    person_id INTEGER,
    actor_name TEXT,
    character_name TEXT,
    cast_order INTEGER
);

CREATE TABLE IF NOT EXISTS crew (
    crew_row_id INTEGER PRIMARY KEY,
    movie_id INTEGER REFERENCES movies(movie_id),
    person_id INTEGER,
    person_name TEXT,
    job VARCHAR(100),
    department VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS movie_keywords (
    movie_id INTEGER REFERENCES movies(movie_id),
    keyword_id INTEGER,
    keyword_name TEXT,
    PRIMARY KEY (movie_id, keyword_id)
);