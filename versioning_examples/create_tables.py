from utils import get_duckdb_conn


def table_creation(duckdb_conn):
    duckdb_conn.sql("""
        CREATE TABLE IF NOT EXISTS user_dim(
            user_id INTEGER,
            first_name TEXT,
            last_name TEXT,
            job_title TEXT
        )
    """)

    duckdb_conn.sql("""
        CREATE TABLE IF NOT EXISTS stg_user(
            user_id INTEGER,
            first_name TEXT,
            last_name TEXT,
            job_title TEXT
        )
    """)


def main():
    duckdb_conn = get_duckdb_conn()
    table_creation(duckdb_conn)


if __name__ == "__main__":
    main()
