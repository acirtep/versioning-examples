import datetime
import sys

from utils import get_duckdb_conn, timeit


@timeit
def process_dim_data(**kwargs):
    version_id = kwargs.get("version_id")
    start_process_time = datetime.datetime.now().isoformat()

    duckdb_conn = get_duckdb_conn()
    with duckdb_conn.begin():
        duckdb_conn.sql("""
            MERGE INTO user_dim
            USING stg_user src
            USING (user_id)
            WHEN MATCHED AND (src.first_name <> user_dim.first_name OR
                    src.last_name <> user_dim.last_name OR
                    src.job_title <> user_dim.job_title )
            THEN UPDATE SET
                first_name = src.first_name,
                last_name = src.last_name,
                job_title = src.job_title
            WHEN NOT MATCHED THEN INSERT
        """)

        duckdb_conn.sql("""
            MERGE INTO user_dim
            USING stg_user src
            USING (user_id)
            WHEN NOT MATCHED BY SOURCE THEN DELETE
        """)

        duckdb_conn.sql(f"""
            CALL set_commit_message(
                NULL,
                'user_dim',
                extra_info => '{{''version_id'': {version_id}, ''start_process_time'':{start_process_time}}}'
            )
        """)

        duckdb_conn.commit()


def main():
    version_id = sys.argv[1]
    process_dim_data(version_id=version_id, execution_type="ducklake")


if __name__ == "__main__":
    main()
