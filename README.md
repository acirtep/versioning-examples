# versioning
Repo for versioning with SCD2 and open source table format

Requirements:
    - `Python >= 3.13`
    - `uv`
    - `make`
    - `Docker`
    - `docker compose`

1. `make setup-project` to install
2. `make generate-fake-data` to generate fake data under `/data/in_raw`
3. `make process-ducklake-docker` to process the data in ducklake

Medium article: https://medium.com/p/d4ec74f76c55 
