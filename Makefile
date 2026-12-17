.PHONY: test dry-run install clean

test:
	python -m unittest discover -s tests -v

dry-run:
	python src/fan_controller.py --dry-run --once

install:
	python -m pip install -r requirements.txt

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__ .pytest_cache
