SHELL := /bin/bash
.PHONY: test test-all test-ui

test:
ifdef AGENT
	set -a; source .env; set +a; npx promptfoo@latest eval --config test/$(AGENT)/promptfooconfig.yaml
else
	@bash scripts/select-agent.sh
endif

test-all:
	@set -a; source .env; set +a; \
	pids=(); \
	for agent in $$(ls -d test/*/); do \
		agent_name=$$(basename $$agent); \
		echo "▶ Iniciando $$agent_name..."; \
		npx promptfoo@latest eval --config test/$$agent_name/promptfooconfig.yaml \
			--output /tmp/promptfoo-$$agent_name.json 2>&1 | sed "s/^/[$$agent_name] /" & \
		pids+=($$!); \
	done; \
	failed=0; \
	for pid in "$${pids[@]}"; do wait $$pid || failed=1; done; \
	exit $$failed

test-ui:
	npx promptfoo@latest view
