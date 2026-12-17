.PHONY: build test demo grafico serve assets check clean
build:
	./bin/ara1226 --version
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1226 demo
grafico:
	./bin/ara1226 grafico assets/grafico.svg
serve:
	./bin/ara1226 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara1226 grafico /tmp/ara1226-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1226-grafico-check.svg
	./bin/ara1226 demo > /dev/null
	./bin/ara1226 diagnostico exemplo/linha.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
