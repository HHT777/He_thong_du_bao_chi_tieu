.PHONY: setup lint test check run exp-quick exp-all e2e

setup lint test check run exp-quick exp-all e2e:
	python scripts/tasks.py $@
