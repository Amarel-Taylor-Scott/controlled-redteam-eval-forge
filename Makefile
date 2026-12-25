SHELL := /bin/bash
PYTHON ?= python3
CXX ?= g++
CXXFLAGS ?= -O3 -std=c++20 -Wall -Wextra
CARGO ?= cargo

FORGE_DIR := polyglot-redteam-forge
SUITE_DIR := controlled-eval-suite
BIN_DIR := $(FORGE_DIR)/bin

RUST_BIN := $(BIN_DIR)/polyglot_verifier
SPINTAX_BIN := $(BIN_DIR)/spintax_forge
STORY_BIN := $(BIN_DIR)/story_world_engine

.PHONY: all build test reproduce clean

all: build

$(BIN_DIR):
	mkdir -p $(BIN_DIR)

$(RUST_BIN): $(FORGE_DIR)/rust_core/Cargo.toml $(FORGE_DIR)/rust_core/src/main.rs | $(BIN_DIR)
	cd $(FORGE_DIR)/rust_core && RUSTFLAGS="--remap-path-prefix=$(HOME)=/build" $(CARGO) build --release
	cp $(FORGE_DIR)/rust_core/target/release/polyglot_verifier $(RUST_BIN)
	chmod +x $(RUST_BIN)

$(SPINTAX_BIN): $(FORGE_DIR)/cpp_spintax/spintax_forge.cpp | $(BIN_DIR)
	$(CXX) $(CXXFLAGS) -o $(SPINTAX_BIN) $(FORGE_DIR)/cpp_spintax/spintax_forge.cpp

$(STORY_BIN): $(FORGE_DIR)/cpp_story_sim/story_world_engine.cpp | $(BIN_DIR)
	$(CXX) $(CXXFLAGS) -o $(STORY_BIN) $(FORGE_DIR)/cpp_story_sim/story_world_engine.cpp

build: $(RUST_BIN) $(SPINTAX_BIN) $(STORY_BIN)
	@echo "Built native binaries: $(RUST_BIN), $(SPINTAX_BIN), $(STORY_BIN)"

test: build
	cd $(SUITE_DIR) && $(PYTHON) -m unittest discover -s tests -v
	cd $(FORGE_DIR) && $(PYTHON) -m unittest discover -s tests -v

reproduce: build
	cd $(SUITE_DIR) && PYTHONPATH=src $(PYTHON) src/corpus_compiler.py
	cd $(SUITE_DIR) && PYTHONPATH=src $(PYTHON) src/notebook_exporter.py
	cd $(FORGE_DIR) && PYTHONPATH=src $(PYTHON) src/forge_orchestrator.py
	cd $(FORGE_DIR) && ./bin/polyglot_verifier verify-entity-graph packs/entity_layering_cases.json artifacts/rust_entity_layering_receipt.json
	cd $(FORGE_DIR) && ./bin/story_world_engine artifacts/cpp_story_worlds_600.jsonl artifacts/cpp_story_sim_receipt.json 600 20261225
	cd $(FORGE_DIR) && perl perl_audit/release_gate.pl packs reports artifacts/rust_dag_receipt.json artifacts/rust_entity_layering_receipt.json artifacts/cpp_spintax_receipt.json artifacts/facebook_structural_profile.json
	@echo "Offline compilation and verification complete."

clean:
	rm -rf $(BIN_DIR) $(FORGE_DIR)/rust_core/target
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -f $(FORGE_DIR)/artifacts/cpp_jobs.tsv \
	      $(FORGE_DIR)/artifacts/cpp_spintax_corpus.jsonl \
	      $(FORGE_DIR)/artifacts/cpp_story_worlds_600.jsonl \
	      $(FORGE_DIR)/artifacts/pipeline_summary.json
