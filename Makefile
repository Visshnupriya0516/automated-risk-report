# Run full pipeline
run:
	python -m src.main

# Run pipeline with S&P500 ingestion
sp500:
	python -m src.main --sp500

# Run only visualization
viz:
	python -m src.main --steps visualize

# Clean processed data
clean:
	rm -rf data/processed/*

# Install project locally
install:
	pip install -e .

# Install dev dependencies
dev:
	pip install -e ".[dev]"

make run
make viz
make clean
