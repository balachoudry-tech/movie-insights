# Movie Insights: TMDB Movie Analytics

An end-to-end data analytics project exploring the movie industry using PostgreSQL, Python, Pandas, Seaborn, Matplotlib and Streamlit.

## 1. Project Overview

This project analyzes approximately 2,500 movies from The Movie Database (TMDB) using six relational datasets. It covers data cleaning, relational database design, SQL analysis, exploratory data analysis, visualization and interactive dashboard development.

## 2. Tech Stack

- Python 3.12
- PostgreSQL 17
- SQLAlchemy and Psycopg2
- Pandas and NumPy
- Matplotlib and Seaborn
- Jupyter Notebook
- Streamlit

## 3. Project Structure

```text
movie-insights/
├── analysis/
│   ├── 01_data_cleaning.py
│   ├── 02_sql_analysis.py
│   ├── 03_pandas_analysis.py
│   └── 04_visualization.py
├── data/
├── database/
│   └── schema.sql
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_sql_analysis.ipynb
│   ├── 03_pandas_analysis.ipynb
│   └── 04_visualization.ipynb
├── outputs/
│   └── charts/
├── utils/
│   └── db_connection.py
├── app.py
├── requirements.txt
└── README.md
```

## 4. Setup Instructions

### Install Dependencies

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Configure PostgreSQL

Create a PostgreSQL database named:

```text
tmdb_analytics
```

Configure the database connection in `utils/db_connection.py`.

### Run the Analysis Pipeline

```bash
python -m analysis.01_data_cleaning
python -m analysis.02_sql_analysis
python -m analysis.03_pandas_analysis
python -m analysis.04_visualization
```

### Run the Streamlit Application

```bash
streamlit run app.py
```
