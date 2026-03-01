# TripsByRoRo

Config-first Python solver for the `Trips by Roamy` frontier in the MrBeast x Salesforce Million Dollar Puzzle.

## What this repo contains

This repo is a clean standalone extraction of the Roamy solver from the larger research workspace. It includes:

- solver code in `roamy_solver/`
- configs in `configs/roamy/`
- tests in `tests/`
- offline support data in `data/solver/`
- the minimum cached puzzle inputs from `memory-bank/` that the solver needs to run

It does not include the entire historical workspace, scratch notes, or large PDF exports.

## Problem model

The solver treats `Trips by Roamy` as a configurable hypothesis engine, not a single hardcoded truth.

It can:
- normalize location names from current March 1 puzzle data
- resolve coordinates from cached geocoding and manual overrides
- generate ranked `Stage1 -> Stage2 -> Stage1` triplets using great-circle geometry
- apply optional Stage 1 pair constraints
- search for candidate 40-row assemblies in multiple modes
- score candidate decodes for English-likeness
- emit machine-readable and human-readable reports

## Included puzzle inputs

Primary inputs used by default:

- `memory-bank/parsed/stage1-delfinadap-51.tsv`
- `memory-bank/parsed/stage1-huntthebeast-locations.tsv`
- `memory-bank/parsed/stage2-delfinadap-locations.tsv`
- `memory-bank/analysis/stage1-answer-pairs.tsv`
- `memory-bank/analysis/geocode_cache_nominatim.json`
- `memory-bank/analysis/source-of-truth-2026-03-01.md`
- `memory-bank/analysis/trips-by-roamy-frontier-reset-2026-03-01.md`

## Design choices

The solver intentionally avoids baking in fragile assumptions such as:
- exactly 91 Stage 1 nodes
- one mandatory chain rule
- a strict 0.20 km cutoff only
- one fixed decode projection

Default behavior:
- uses the March 1 workspace snapshot as source of truth
- runs fully offline
- uses cross-track plus segment-bounds checks
- treats midpoint closeness as a ranking signal, not a hard rule
- treats Stage 1 pair constraints as soft by default
- defaults to grouped solving order: `car`, then `horse`, then `plane`

## Quick start

Requirements:
- Python 3.11+

Run from repo root.

### Generate ranked triplets

```bash
python -m roamy_solver.main generate --config configs/roamy/default.json
```

### Solve with default hypothesis settings

```bash
python -m roamy_solver.main solve --config configs/roamy/default.json
```

### Re-render reports from latest outputs

```bash
python -m roamy_solver.main report --config configs/roamy/default.json
```

### Run tests

```bash
python -m unittest discover -s tests -v
```

## Configs

Available configs:
- `configs/roamy/default.json`
- `configs/roamy/strict_chain.json`
- `configs/roamy/unordered.json`
- `configs/roamy/pairs_only.json`

These let you vary:
- node universe
- pair policy
- geometry mode and tolerance
- path vs cycle vs unordered search
- search width and result limits

## Output artifacts

Generated outputs are written to `outputs/` and ignored by git.

Key files:
- `outputs/run_manifest.json`
- `outputs/triplets_all.jsonl`
- `outputs/triplets_pruned.jsonl`
- `outputs/triplets_summary.tsv`
- `outputs/graph_summary.json`
- `outputs/top_candidates.json`
- `outputs/top_candidates.md`

## Current limitation

`data/solver/stage1_symbol_map.tsv` is included as a scaffold and may be incomplete or blank for many locations.

That means:
- geometry and graph search work
- candidate assemblies are produced
- decode streams may still be underspecified until the Stage 1 letter mapping is improved

## Repo structure

```text
configs/roamy/         Solver configs
roamy_solver/          Python package
tests/                 Unit and integration-style tests
data/solver/           Aliases, overrides, quadgrams, word list, registry, symbol map
memory-bank/parsed/    Minimal puzzle inputs
memory-bank/analysis/  Minimal supporting research inputs
```

## Best files to read first

- `roamy_solver/README.md`
- `configs/roamy/default.json`
- `outputs/top_candidates.md` after a solve run
- `data/solver/stage1_symbol_map.tsv`

## Status

This repo is intended to be the clean execution repo for solver work. It is not the full archive of all community puzzle research.