CHART_DIR := helm/umbrella-chart
RELEASE ?= observability
NAMESPACE ?= observability
ENV ?= dev

.PHONY: deps
deps:
	helm dependency update $(CHART_DIR)

.PHONY: lint
lint:
	helm lint $(CHART_DIR)

.PHONY: render
render:
	helm template $(RELEASE) $(CHART_DIR) -n $(NAMESPACE) -f $(CHART_DIR)/values.yaml -f $(CHART_DIR)/values-$(ENV).yaml

.PHONY: install
install: deps
	helm upgrade --install $(RELEASE) $(CHART_DIR) -n $(NAMESPACE) --create-namespace -f $(CHART_DIR)/values.yaml -f $(CHART_DIR)/values-$(ENV).yaml

.PHONY: uninstall
uninstall:
	helm uninstall $(RELEASE) -n $(NAMESPACE) || true

