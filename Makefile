# CanVeg-LKIF-hydroclimatic-stress. Paths are relative to the repository root.
PY ?= python3
RUN_DIR ?= run_dir
OUT ?= reproducibility/audit_outputs/rerun

.PHONY: all setup smoke test audit-daily audit-contrasts audit-full analyse figures simulate jobs clean
all: smoke audit-daily

setup:            ## create a virtual environment with pinned versions
	$(PY) -m venv .venv && .venv/bin/pip install -r requirements.txt

smoke:            ## < 1 min: LKIF synthetic self-test + checksums of derived tables + quick claim check
	$(PY) -m unittest discover -s tests -v

test: smoke

audit-daily:      ## ~2 min: recompute the daily headline claims from data/derived (no model outputs needed)
	$(PY) reproducibility/audit_daily_claims.py data/derived $(OUT)

audit-contrasts:  ## ~4 min: hydraulic contrasts with paired year bootstrap (set NSEED for seed sensitivity)
	$(PY) reproducibility/audit_contrasts.py data/derived $(OUT) $(or $(NSEED),1)

audit-full:       ## ~3 min: needs $(RUN_DIR) with met*/ and out*/ extracted from data/LARGE_FILES.md archives
	$(PY) reproducibility/audit_from_model_outputs.py $(RUN_DIR) $(OUT)

analyse:          ## original analysis scripts (portable copies); needs $(RUN_DIR); ~1 h with bootstraps
	cd $(RUN_DIR) && CANVEG_RUN_DIR=$(abspath $(RUN_DIR)) $(PY) $(abspath analysis/analyse_5sites.py) && \
	  CANVEG_RUN_DIR=$(abspath $(RUN_DIR)) PYTHONPATH=$(abspath analysis):$(abspath information_flow) $(PY) $(abspath analysis/analyse_review.py)
	$(PY) analysis/multiscale/analyse_multiscale.py $(RUN_DIR)

figures:          ## regenerate Figures 1-9, A1-A4 from results/ (see documentation/Repository_Structure.md)
	@echo "Run the scripts in figures/ from the run directory; see Repository_Structure.md section 4"

jobs:             ## write all Octave job lines (1,098 runs)
	$(PY) experiments/make_jobs.py all > $(RUN_DIR)/jobs.txt

simulate: jobs    ## re-run the canopy model; needs GNU Octave 8.4 and the full model (model/README.md); ~10-15 CPU-h
	cd $(RUN_DIR) && CANVEG_RUN_DIR=$(abspath $(RUN_DIR)) $(PY) $(abspath experiments/run_jobs.py) jobs.txt 2

clean:
	rm -rf $(OUT) __pycache__ */__pycache__
