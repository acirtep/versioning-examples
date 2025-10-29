.PHONY: setup-project generate-fake-user-data process-ducklake

setup-project:
	uv sync


generate-fake-user-data:
	uv run ./versioning_examples/generate_fake_user_data.py


process-ducklake-docker:
	rm -rf ./data/out_ducklake/main/*
	rm -rf ./data/out_ducklake/metadata.ducklake
	docker-compose up
