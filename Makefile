.DEFAULT_GOAL := help
.PHONY: help deploy deploy-full deploy-src connect run oled-test

help:
	@echo "make deploy      - precompile pie/ to .mpy and copy our own files (boot.py, code.py, pie/...) to the board"
	@echo "make deploy-full - same, plus the vendored kmk/ and lib/ (after adding/updating a library)"
	@echo "make deploy-src  - plain .py instead of .mpy (slow boot, readable tracebacks); FULL=1 for kmk/ and lib/ too"
	@echo "make connect     - serial console (tio)"
	@echo "make run         - deploy, then serial console"
	@echo "DRY=1 previews a deploy without writing; paths, board UID and mpy-cross location: .env"

deploy:
	@scripts/deploy-mpy.sh

deploy-full:
	@FULL=1 scripts/deploy-mpy.sh

deploy-src:
	@scripts/deploy.sh

connect:
	@scripts/connect.sh

run:
	@scripts/deploy-and-connect.sh

oled-test:
	@scripts/run-on-board.sh tools/oled_tilegrid_test.py
