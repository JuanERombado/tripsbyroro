from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

from .models import DecodeCandidate, GraphBundle, ProblemBundle, SolveConfig, Triplet, ROOT


def _asdict(value: Any) -> Any:
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, dict):
        return {key: _asdict(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_asdict(item) for item in value]
    return value


def ensure_output_dir() -> Path:
    output_dir = ROOT / "outputs"
    output_dir.mkdir(exist_ok=True)
    return output_dir


def write_generation_artifacts(problem: ProblemBundle, triplets: list[Triplet], graph: GraphBundle | None = None, raw_triplets: list[Triplet] | None = None) -> None:
    output_dir = ensure_output_dir()
    triplets_all_path = output_dir / "triplets_all.jsonl"
    triplets_pruned_path = output_dir / "triplets_pruned.jsonl"
    summary_path = output_dir / "triplets_summary.tsv"
    source_triplets = raw_triplets if raw_triplets is not None else triplets
    with triplets_all_path.open("w", encoding="utf-8") as handle:
        for idx, triplet in enumerate(source_triplets):
            payload = _asdict(triplet)
            payload["triplet_id"] = idx
            handle.write(json.dumps(payload, ensure_ascii=True) + "\n")
    with triplets_pruned_path.open("w", encoding="utf-8") as handle:
        for idx, triplet in enumerate(triplets):
            payload = _asdict(triplet)
            payload["triplet_id"] = idx
            handle.write(json.dumps(payload, ensure_ascii=True) + "\n")
    lines = ["triplet_id\tmode\tmid_id\tleft_id\tright_id\tgeometry_score\tcross_track_km\tseeded_match"]
    for idx, triplet in enumerate(triplets):
        lines.append(
            f"{idx}\t{triplet.mode}\t{triplet.mid_id}\t{triplet.left_id}\t{triplet.right_id}\t{triplet.geometry_score:.8f}\t{triplet.cross_track_km:.8f}\t{triplet.seeded_match}"
        )
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    manifest = {
        "config": _asdict(problem.config),
        "problem_metadata": problem.metadata,
        "missing_coordinates": list(problem.missing_coordinates),
        "triplet_count": len(triplets),
    }
    if graph is not None:
        manifest["graph_metadata"] = graph.metadata
    (output_dir / "run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def write_reports(results: list[DecodeCandidate], problem: ProblemBundle, config: SolveConfig, graph: GraphBundle | None = None, triplets: list[Triplet] | None = None, raw_triplets: list[Triplet] | None = None) -> None:
    output_dir = ensure_output_dir()
    if triplets is not None:
        write_generation_artifacts(problem, triplets, graph, raw_triplets=raw_triplets)
    graph_summary = {
        "target_length": len(problem.stage2_locations),
        "stage1_count": len(problem.stage1_locations),
        "stage2_count": len(problem.stage2_locations),
        "mode_counts": problem.metadata.get("stage2_mode_counts", {}),
        "pair_count": len(problem.pairs),
        "missing_coordinates": list(problem.missing_coordinates),
        "graph_triplet_count": 0 if graph is None else len(graph.triplets),
    }
    (output_dir / "graph_summary.json").write_text(json.dumps(graph_summary, indent=2), encoding="utf-8")
    (output_dir / "top_candidates.json").write_text(json.dumps([_asdict(item) for item in results], indent=2), encoding="utf-8")

    lines = [
        "# Roamy Solver Report",
        "",
        "## Config",
        f"- node_universe: `{config.node_universe}`",
        f"- pair_policy: `{config.pair_policy}`",
        f"- geometry_mode: `{config.geometry_mode}`",
        f"- chain_mode: `{config.chain_mode}`",
        f"- tolerance_km: `{config.tolerance_km}`",
        "",
        "## Inputs",
        f"- Stage 1 active locations: `{len(problem.stage1_locations)}`",
        f"- Stage 2 active locations: `{len(problem.stage2_locations)}`",
        f"- Pair rows loaded: `{len(problem.pairs)}`",
        f"- Stage 2 mode counts: `{problem.metadata.get('stage2_mode_counts', {})}`",
        f"- Missing coordinates: `{len(problem.missing_coordinates)}`",
        "",
        "## Top Candidates",
    ]
    if not results:
        lines.extend(["", "No complete candidate assemblies found for this run."])
    for rank, candidate in enumerate(results[: config.top_k_results], start=1):
        lines.extend(
            [
                "",
                f"### Candidate {rank}",
                f"- total: `{candidate.score_total:.6f}`",
                f"- geometry: `{candidate.score_geometry:.6f}`",
                f"- language: `{candidate.score_language:.6f}`",
                f"- constraints: `{candidate.score_constraints:.6f}`",
                f"- left: `{candidate.left_symbol_stream}`",
                f"- right: `{candidate.right_symbol_stream}`",
                f"- shared: `{candidate.shared_symbol_stream}`",
                f"- notes: `{'; '.join(candidate.notes)}`",
            ]
        )
    (output_dir / "top_candidates.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def render_existing_reports() -> None:
    output_dir = ensure_output_dir()
    top_candidates = json.loads((output_dir / "top_candidates.json").read_text(encoding="utf-8"))
    manifest = json.loads((output_dir / "run_manifest.json").read_text(encoding="utf-8"))
    lines = [
        "# Roamy Solver Report",
        "",
        "## Manifest",
        f"- stage1_count: `{manifest.get('problem_metadata', {}).get('stage1_count', 'n/a')}`",
        f"- stage2_count: `{manifest.get('problem_metadata', {}).get('stage2_count', 'n/a')}`",
        f"- triplet_count: `{manifest.get('triplet_count', 'n/a')}`",
        "",
        "## Top Candidates",
    ]
    for rank, candidate in enumerate(top_candidates, start=1):
        lines.extend(
            [
                "",
                f"### Candidate {rank}",
                f"- total: `{candidate['score_total']:.6f}`",
                f"- left: `{candidate['left_symbol_stream']}`",
                f"- right: `{candidate['right_symbol_stream']}`",
                f"- shared: `{candidate['shared_symbol_stream']}`",
            ]
        )
    (output_dir / "top_candidates.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
