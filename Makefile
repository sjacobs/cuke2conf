# Makefile

# Standard-Ziel, wenn man nur "make" eingibt
.DEFAULT_GOAL := all

# 1. Wheel bauen
build:
	python -m build

# 2. Test-Umgebung installieren (inkl. Projekt)
install-test:
	pip install -e ".[test]"

# 3. Tests ausführen (mit Coverage)
test:
	pytest -q --cov=cuke2confluence --cov-report=term-missing

# 4. Alles in einem Rutsch
all: build install-test test
