# frontier-audit

Pure-stdlib Python CLI to validate **Frontier Method** JSONL registries, compute regime transitions strictly on ordered adjacent axes, and render SVG frontier maps.

- **Method Paper (Paper 1):** [https://doi.org/10.5281/zenodo.25565840](https://doi.org/10.5281/zenodo.25565840)
- **License:** AGPL-3.0-only

## Install

    pip install frontier-audit

## Quickstart

    frontier-audit check frontier_registry.jsonl
    frontier-audit plot frontier_registry.jsonl --out map.svg
    frontier-audit self-test

![Paper 65: First-collision boundary map](https://raw.githubusercontent.com/Betriomf/frontier-audit/main/docs/paper65_phi_ratio_vs_fib.png)
