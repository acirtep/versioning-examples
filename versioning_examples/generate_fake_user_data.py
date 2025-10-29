import duckdb
from faker import Faker

from constants import DATA_RAW_PATH
from utils import timeit, logger


@timeit
def gen_fake_first_names(duckdb_conn, fake):
    first_names = [fake.first_name() for _ in range(1000)]
    duckdb_conn.values([list(set(first_names))]).select(
        "unnest(col0) as first_name"
    ).to_table("fake_first_names")


@timeit
def gen_fake_last_names(duckdb_conn, fake):
    last_names = [fake.last_name() for _ in range(1000)]
    duckdb_conn.values([list(set(last_names))]).select(
        "unnest(col0) as last_name"
    ).to_table("fake_last_names")


@timeit
def gen_fake_jobs(duckdb_conn, fake):
    jobs = [fake.job() for _ in range(50)]
    duckdb_conn.values([list(set(jobs))]).select("unnest(col0) as job_title").to_table(
        "fake_jobs"
    )


@timeit
def gen_fake_reference_data(duckdb_conn):
    fake = Faker()
    Faker.seed(256)

    gen_fake_first_names(duckdb_conn, fake)
    gen_fake_last_names(duckdb_conn, fake)
    gen_fake_jobs(duckdb_conn, fake)


@timeit
def gen_fake_user_data(duckdb_conn):
    duckdb_conn.sql(f"""
        SELECT
            row_number() over (order by first_name, last_name, job_title) as user_id,
            first_name,
            last_name,
            job_title
        FROM fake_first_names
        CROSS JOIN fake_last_names
        CROSS JOIN fake_jobs
    """).to_table("fake_user_data")


@timeit
def gen_fake_data_v1(duckdb_conn):
    duckdb_conn.sql("""
        FROM fake_user_data
        ORDER BY hash(rowid)
        LIMIT 1_000_000
        OFFSET 1_000_000
    """).to_table("fake_data")


@timeit
def gen_fake_data_v2(duckdb_conn):
    with duckdb_conn.cursor().begin():
        duckdb_conn.sql("""
            FROM fake_user_data
            ORDER BY hash(rowid)
            LIMIT 100_000
            OFFSET 10_000_000
        """).insert_into("fake_data")

        duckdb_conn.sql("""
            UPDATE fake_data 
            SET job_title = 'Data Engineer'
            FROM (
                SELECT user_id
                FROM fake_data
                ORDER BY hash(rowid)
                LIMIT 10_000
            ) src
            WHERE fake_data.user_id = src.user_id
        """)

        duckdb_conn.sql("""
            DELETE FROM fake_data
            WHERE user_id IN (SELECT user_id from fake_data ORDER BY hash(rowid) LIMIT 5_000)
        """)
        duckdb_conn.commit()


@timeit
def gen_fake_data_v3(duckdb_conn):
    with duckdb_conn.cursor().begin():
        duckdb_conn.sql("""
            UPDATE fake_data 
            SET job_title = 'Something Something'
            FROM (
                SELECT user_id
                FROM fake_data
                WHERE job_title != 'Data Engineer'
                ORDER BY hash(rowid)
                LIMIT 10_000
            ) src
            WHERE fake_data.user_id = src.user_id
        """)

        duckdb_conn.sql("""
            UPDATE fake_data 
            SET job_title = 'Something Something'
            FROM (
                SELECT user_id
                FROM fake_data
                WHERE job_title = 'Data Engineer'
                ORDER BY hash(rowid)
                LIMIT 2_000
            ) src
            WHERE fake_data.user_id = src.user_id
        """)

        duckdb_conn.sql("""
            DELETE FROM fake_data
            WHERE user_id IN (SELECT user_id from fake_data ORDER BY hash(rowid) LIMIT 1_000)
        """)

        duckdb_conn.commit()


@timeit
def save_fake_data(duckdb_conn, version_id):
    duckdb_conn.table("fake_data").to_csv(
        f"{DATA_RAW_PATH}/user-2025-0{version_id}-01.csv"
    )


def main():
    duckdb_conn = duckdb.connect()

    gen_fake_reference_data(duckdb_conn)
    gen_fake_user_data(duckdb_conn)

    gen_fake_data_v1(duckdb_conn)
    save_fake_data(duckdb_conn, version_id=1)
    gen_fake_data_v2(duckdb_conn)
    save_fake_data(duckdb_conn, version_id=2)
    gen_fake_data_v3(duckdb_conn)
    save_fake_data(duckdb_conn, version_id=3)

    for version_id in range(1, 4):
        number_of_records = (
            duckdb_conn.read_csv(f"{DATA_RAW_PATH}/user-2025-0{version_id}-01.csv")
            .count("*")
            .fetchone()[0]
        )
        if number_of_records == 0:
            logger.error(
                f"Something went wrong, no data exported for version {version_id}"
            )
        logger.info(f"Exported {number_of_records} for version {version_id}")


if __name__ == "__main__":
    main()
