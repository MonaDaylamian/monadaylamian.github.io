.PHONY: build preview test refresh verify
build:
	python -m portfolio.build
preview: build
	@sleep 1 && open http://127.0.0.1:8000 &
	python -m http.server 8000 --bind 127.0.0.1 --directory dist
test:
	python -m pytest -q
refresh:
	python -m portfolio.pipeline
verify:
	python -m portfolio.verify
