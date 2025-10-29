import sys

from constants import DATA_RAW_PATH
from utils import get_duckdb_conn, timeit


@timeit
def process_stg_data(**kwargs):
    version_id = kwargs.get("version_id")
    duckdb_conn = get_duckdb_conn()

    with duckdb_conn.begin():
        duckdb_conn.sql("TRUNCATE TABLE stg_user")
        duckdb_conn.sql(f"""
            SELECT
                user_id,
                first_name,
                last_name,
                job_title
            FROM '{DATA_RAW_PATH}/user-2025-0{version_id}-01.csv' src
        """).insert_into("stg_user")
        duckdb_conn.sql(f"""
            CALL set_commit_message(
                NULL,
                'stg_user',
                extra_info => '{{''version_id'': {version_id}}}'
            )
        """)
        duckdb_conn.commit()


def main():
    version_id = sys.argv[1]
    process_stg_data(version_id=version_id, execution_type="ducklake")


if __name__ == "__main__":
    main()
