PYTHON ?= python3

.PHONY: help build test check snapshot install uninstall clean

help:
	@echo "make build     Sync bin/cedar from src/cedar.py"
	@echo "make test      Run the full unittest suite (stdlib only)"
	@echo "make check     build + verify sync + run tests"
	@echo "make snapshot  Render one frame to the terminal (non-interactive)"
	@echo "make install   Install to ~/.local (same as ./install.sh)"
	@echo "make uninstall Remove cedar from ~/.local"
	@echo "make clean     Remove test caches"

build:
	cp src/cedar.py bin/cedar
	chmod +x bin/cedar src/cedar.py

test:
	$(PYTHON) -m unittest discover -s tests -v

check: build test

snapshot:
	$(PYTHON) src/cedar.py --snapshot 2 --no-intro

install:
	./install.sh

uninstall:
	./install.sh --uninstall

clean:
	rm -rf __pycache__ tests/__pycache__ src/__pycache__ .pytest_cache
