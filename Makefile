.PHONY: check validate

check:
	./scripts/check.sh

validate:
	@for dir in plugins/*/; do omarchy plugin validate "$${dir%/}"; done
