from __future__ import annotations

import argparse
from pathlib import Path

from .graph_solver import build_graph, solve_graph
from .io import load_config, load_problem
from .reporting import render_existing_reports, write_generation_artifacts, write_reports
from .triplet_generator import generate_triplets_inventory


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Roamy hypothesis solver")
    parser.add_argument("command", choices=("generate", "solve", "report"))
    parser.add_argument("--config", required=True, help="Path to JSON config")
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    config_path = Path(args.config).resolve()
    if args.command == "report":
        render_existing_reports()
        return
    config = load_config(config_path)
    problem = load_problem(config)
    raw_triplets, triplets = generate_triplets_inventory(problem)
    graph = build_graph(triplets, config, problem)
    if args.command == "generate":
        write_generation_artifacts(problem, triplets, graph, raw_triplets=raw_triplets)
        print(f"Generated {len(triplets)} triplets across {len(problem.stage2_locations)} Stage 2 locations.")
        return
    results = solve_graph(graph, config)
    write_reports(results, problem, config, graph=graph, triplets=triplets, raw_triplets=raw_triplets)
    print(f"Generated {len(triplets)} triplets and {len(results)} ranked candidate assemblies.")


if __name__ == "__main__":
    main()
