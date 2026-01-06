.PHONY: setup generate clean

setup:
	python3 -m venv venv
	./venv/bin/pip install -r requirements.txt

generate:
	./venv/bin/python -m src.main --users 5000

clean:
	rm -f output/asana_simulation.sqlite
