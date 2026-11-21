PYTHON := .venv/Scripts/python.exe

.PHONY: setup lint test check run exp-quick exp-all e2e
setup:
	py -3.11 -m venv .venv
	$(PYTHON) -m pip install -e ".[dev]"

lint:
	$(PYTHON) -m ruff check app src experiments scripts tests
	$(PYTHON) -m ruff format --check app src experiments scripts tests

test:
	$(PYTHON) -m pytest

check: lint test
	$(PYTHON) scripts/check_traceability.py
	$(PYTHON) scripts/check_legacy_untouched.py

run:
	@echo "chưa triển khai ở P4"

exp-quick:
	@echo "chưa triển khai ở P1"

exp-all:
	@echo "chưa triển khai ở P1"

e2e:
	@echo "chưa triển khai ở P6"

