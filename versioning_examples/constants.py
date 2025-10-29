from pathlib import Path

BASE_PATH = Path(__file__)

DATA_PATH = BASE_PATH.parent.parent / "data"
DATA_RAW_PATH = DATA_PATH / "in_raw"

DATA_DUCKLAKE_PATH = DATA_PATH / "out_ducklake"
DATA_DUCKLAKE_METADATA_PATH = DATA_DUCKLAKE_PATH / "metadata.ducklake"
