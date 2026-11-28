.PHONY: setup lint test check run exp-quick exp-all e2e all demo clean-check

setup lint test check run exp-quick exp-all e2e all demo clean-check:
	python scripts/tasks.py $@
