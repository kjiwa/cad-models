# Root Makefile to coordinate builds across all model directories

# Discover all model directories under models/ containing a Makefile
PROJECTS := $(patsubst %/,%,$(dir $(wildcard models/*/Makefile)))
MODELS := $(notdir $(PROJECTS))

FANOUT_TARGETS := stl 3mf preview presets check bundle clean

.PHONY: all setup dist help readme $(MODELS) $(FANOUT_TARGETS)

all: $(MODELS)

$(MODELS):
	@echo "==> Building in $@"
	@$(MAKE) -C models/$@ all

define fanout
$(1): $(addprefix $(1)-,$(MODELS))

$(1)-%:
	@echo "==> Running $(1) in $$*"
	@$$(MAKE) -C models/$$* $(1)
endef

$(foreach target,$(FANOUT_TARGETS),$(eval $(call fanout,$(target))))

dist: all bundle
	@mkdir -p dist
	@find $(wildcard $(addsuffix /build,$(PROJECTS))) -maxdepth 1 -type f \( -name "*.stl" -o -name "*.3mf" -o -name "*.png" \) -exec cp -f {} dist/ \;
	@echo "==> Packaged distribution artifacts in dist/:"
	@ls -la dist

readme:
	@python3 scripts/readme_params.py $(MODELS)

clean:
	@rm -rf dist

setup:
	@scripts/link-libraries.sh

help:
	@echo "Available targets:"
	@echo "  all      - Build all models (default STL, 3MF, preview, presets)"
	@echo "  stl      - Export default STL for all models"
	@echo "  3mf      - Export default 3MF for all models"
	@echo "  preview  - Export preview PNG images for all models"
	@echo "  presets  - Build all parameter presets across models"
	@echo "  check    - Evaluate every model and preset without rendering geometry"
	@echo "  bundle   - Write verified single-file .scad per model into dist/"
	@echo "  dist     - Build all models and package artifacts, bundles included, into dist/"
	@echo "  readme   - Regenerate the Parameters and Presets sections of every model README"
	@echo "  setup    - Symlink lib/ into user OpenSCAD libraries directory"
	@echo "  clean    - Remove build and dist artifacts"
	@echo "  <model>  - Build a specific model (e.g. make ryobi_40v_battery_holder)"



