import logging
import time

import duckdb

from constants import DATA_DUCKLAKE_PATH, DATA_DUCKLAKE_METADATA_PATH

logger = logging
logger.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)


def timeit(method):
    def timed(*args, **kwargs):
        ts = time.perf_counter()
        result = method(*args, **kwargs)
        te = time.perf_counter()
        execution_time = te - ts
        logging_info = f"""
            Method {method.__name__}
            with {kwargs.get("execution_type")}
            for version {kwargs.get("version_id")}
            executed in {execution_time:.2f} seconds.
        """
        logger.info(logging_info)
        return result

    return timed


def get_duckdb_conn():
    duckdb_conn = duckdb.connect()
    duckdb_conn.sql(
        f"""
        ATTACH 'ducklake:{DATA_DUCKLAKE_METADATA_PATH}'
        AS dl_db
        (DATA_PATH '{DATA_DUCKLAKE_PATH}', OVERRIDE_DATA_PATH true)
        """
    )
    duckdb_conn.sql("USE dl_db")
    duckdb_conn.sql("SET timezone='UTC'")
    return duckdb_conn
