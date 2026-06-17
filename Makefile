.PHONY: test test-all test-ui

ifeq ($(OS),Windows_NT)
PYTHON := .venv\Scripts\python
else
PYTHON := .venv/bin/python
endif

test:
ifdef AGENT
	$(PYTHON) scripts/run_tests.py --agent $(AGENT)
else
	$(PYTHON) scripts/run_tests.py
endif

test-all:
	$(PYTHON) scripts/run_tests.py --all

test-ui:
	$(PYTHON) scripts/run_tests.py --ui
