SRC = .agents/skills/translator/scripts
.PHONY: build test
build:
	mkdir -p build
	python3 -m zipapp $(SRC) -m cards:main -p '/usr/bin/env python3' -o build/ec
test: build
	python3 -m unittest discover
