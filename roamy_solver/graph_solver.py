from __future__ import annotations

import heapq
import json
from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable

from .models import DecodeCandidate, GraphBundle, ProblemBundle, Triplet
from .pair_rules import evaluate_pair
from .scoring import build_candidate


@dataclass(frozen=True)
class SearchState:
    triplet_ids: tuple[int, ...]
    used_mid_mask: int
    current_node: str | None
    first_left_id: str | None
    geometry_sum: float
    constraint_sum: float
    mode_counts: tuple[tuple[str, int], ...]

    def mode_count_map(self) -> dict[str, int]:
        return dict(self.mode_counts)


def build_graph(triplets: list[Triplet], config, problem: ProblemBundle | None = None) -> GraphBundle:
    if problem is None:
        raise ValueError("problem is required")
    triplet_index = {idx: triplet for idx, triplet in enumerate(triplets)}
    adjacency: dict[str, list[int]] = defaultdict(list)
    incoming: dict[str, list[int]] = defaultdict(list)
    mid_to_bit = {mid_id: idx for idx, mid_id in enumerate(sorted(problem.stage2_locations))}
    mode_to_triplets: dict[str, list[int]] = defaultdict(list)
    for idx, triplet in triplet_index.items():
        adjacency[triplet.left_id].append(idx)
        incoming[triplet.right_id].append(idx)
        mode_to_triplets[triplet.mode].append(idx)
    metadata = {
        "target_length": len(problem.stage2_locations),
        "mode_counts": problem.metadata.get("stage2_mode_counts", {}),
        "triplet_count": len(triplets),
    }
    return GraphBundle(
        problem=problem,
        triplets=triplets,
        triplet_index=triplet_index,
        adjacency={key: sorted(value) for key, value in adjacency.items()},
        incoming={key: sorted(value) for key, value in incoming.items()},
        mid_to_bit=mid_to_bit,
        mode_to_triplets={key: tuple(sorted(value)) for key, value in mode_to_triplets.items()},
        metadata=metadata,
    )


def solve_graph(graph: GraphBundle, config) -> list[DecodeCandidate]:
    if config.chain_mode == "unordered_set":
        return _solve_unordered(graph)
    if len(graph.triplets) <= min(config.exact_search_threshold, 2000):
        results = _solve_path_dfs(graph)
        if results:
            return results[: config.top_k_results]
    return _solve_path_beam(graph)


def _expected_mode(problem: ProblemBundle, mode_count_map: dict[str, int]) -> str | None:
    mode_targets = problem.metadata.get("stage2_mode_counts", {})
    for mode in problem.config.group_order:
        if mode_count_map.get(mode, 0) < mode_targets.get(mode, 0):
            return mode
    return None


def _mode_counts_tuple(mapping: dict[str, int]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(mapping.items()))


def _state_score(state: SearchState) -> float:
    return state.geometry_sum + state.constraint_sum + (len(state.triplet_ids) * 0.01)


def _can_use_triplet(graph: GraphBundle, state: SearchState, triplet_id: int, expected_mode: str | None) -> bool:
    triplet = graph.triplet_index[triplet_id]
    if expected_mode and triplet.mode != expected_mode:
        return False
    if graph.problem.config.forbid_stage2_reuse:
        bit = 1 << graph.mid_to_bit[triplet.mid_id]
        if state.used_mid_mask & bit:
            return False
    if graph.problem.config.chain_mode in {"path", "cycle"} and state.current_node is not None and triplet.left_id != state.current_node:
        return False
    return True


def _next_state(graph: GraphBundle, state: SearchState, triplet_id: int) -> SearchState:
    triplet = graph.triplet_index[triplet_id]
    bit = 1 << graph.mid_to_bit[triplet.mid_id]
    pair_eval = evaluate_pair(triplet.left_id, triplet.right_id, graph.problem.pair_lookup, graph.problem.config.pair_policy)
    mode_counts = state.mode_count_map()
    mode_counts[triplet.mode] = mode_counts.get(triplet.mode, 0) + 1
    return SearchState(
        triplet_ids=state.triplet_ids + (triplet_id,),
        used_mid_mask=state.used_mid_mask | bit,
        current_node=triplet.right_id,
        first_left_id=state.first_left_id or triplet.left_id,
        geometry_sum=state.geometry_sum + triplet.geometry_score,
        constraint_sum=state.constraint_sum + pair_eval.score_bonus,
        mode_counts=_mode_counts_tuple(mode_counts),
    )


def _complete_candidate(graph: GraphBundle, state: SearchState) -> DecodeCandidate | None:
    target = graph.metadata["target_length"]
    if len(state.triplet_ids) != target:
        return None
    if graph.problem.config.enforce_cycle_close or graph.problem.config.chain_mode == "cycle":
        if state.current_node != state.first_left_id:
            return None
    triplets = [graph.triplet_index[idx] for idx in state.triplet_ids]
    notes = (f"chain_mode={graph.problem.config.chain_mode}", f"length={len(triplets)}")
    return build_candidate(graph.problem, triplets, state.triplet_ids, state.geometry_sum, state.constraint_sum, notes)


def _start_states(graph: GraphBundle) -> list[SearchState]:
    first_mode = graph.problem.config.group_order[0] if graph.problem.config.group_order else None
    states: list[SearchState] = []
    for triplet_id, triplet in graph.triplet_index.items():
        if first_mode and triplet.mode != first_mode:
            continue
        base = SearchState((), 0, None, None, 0.0, 0.0, tuple())
        states.append(_next_state(graph, base, triplet_id))
    states.sort(key=_state_score, reverse=True)
    return states


def _solve_path_beam(graph: GraphBundle) -> list[DecodeCandidate]:
    beam = _start_states(graph)[: graph.problem.config.beam_width]
    best_seen: dict[tuple[str | None, int, int], float] = {}
    target = graph.metadata["target_length"]
    results: list[DecodeCandidate] = []
    for _depth in range(1, target):
        next_states: list[SearchState] = []
        for state in beam:
            mode = _expected_mode(graph.problem, state.mode_count_map())
            candidates = graph.adjacency.get(state.current_node or "", [])
            for triplet_id in candidates:
                if not _can_use_triplet(graph, state, triplet_id, mode):
                    continue
                nxt = _next_state(graph, state, triplet_id)
                key = (nxt.current_node, nxt.used_mid_mask, len(nxt.triplet_ids))
                score = _state_score(nxt)
                if score <= best_seen.get(key, float("-inf")):
                    continue
                best_seen[key] = score
                next_states.append(nxt)
        if not next_states:
            break
        next_states.sort(key=_state_score, reverse=True)
        beam = next_states[: graph.problem.config.beam_width]
    for state in beam:
        candidate = _complete_candidate(graph, state)
        if candidate:
            results.append(candidate)
    results.sort(key=lambda item: item.score_total, reverse=True)
    return results[: graph.problem.config.top_k_results]


def _solve_path_dfs(graph: GraphBundle) -> list[DecodeCandidate]:
    target = graph.metadata["target_length"]
    results: list[DecodeCandidate] = []
    memo: dict[tuple[str | None, int, int], float] = {}

    def visit(state: SearchState) -> None:
        if len(results) >= graph.problem.config.top_k_results:
            return
        if len(state.triplet_ids) == target:
            candidate = _complete_candidate(graph, state)
            if candidate:
                results.append(candidate)
            return
        mode = _expected_mode(graph.problem, state.mode_count_map())
        for triplet_id in graph.adjacency.get(state.current_node or "", []):
            if not _can_use_triplet(graph, state, triplet_id, mode):
                continue
            nxt = _next_state(graph, state, triplet_id)
            key = (nxt.current_node, nxt.used_mid_mask, len(nxt.triplet_ids))
            score = _state_score(nxt)
            if score <= memo.get(key, float("-inf")):
                continue
            memo[key] = score
            visit(nxt)

    for state in _start_states(graph):
        visit(state)
        if len(results) >= graph.problem.config.top_k_results:
            break
    results.sort(key=lambda item: item.score_total, reverse=True)
    return results[: graph.problem.config.top_k_results]


def _solve_unordered(graph: GraphBundle) -> list[DecodeCandidate]:
    mids_by_mode: dict[str, list[str]] = defaultdict(list)
    for mid_id, location in graph.problem.stage2_locations.items():
        mids_by_mode[location.mode or "unknown"].append(mid_id)
    ordered_mids: list[str] = []
    for mode in graph.problem.config.group_order:
        ordered_mids.extend(sorted(mids_by_mode.get(mode, [])))
    remaining = [mid for mid in sorted(graph.problem.stage2_locations) if mid not in ordered_mids]
    ordered_mids.extend(remaining)

    beam = [SearchState((), 0, None, None, 0.0, 0.0, tuple())]
    for mid_id in ordered_mids:
        next_states: list[SearchState] = []
        candidate_ids = [idx for idx, triplet in graph.triplet_index.items() if triplet.mid_id == mid_id]
        for state in beam:
            for triplet_id in candidate_ids:
                if not _can_use_triplet(graph, state, triplet_id, graph.triplet_index[triplet_id].mode):
                    continue
                nxt = _next_state(graph, state, triplet_id)
                next_states.append(nxt)
        if not next_states:
            break
        next_states.sort(key=_state_score, reverse=True)
        beam = next_states[: graph.problem.config.beam_width]

    results: list[DecodeCandidate] = []
    for state in beam:
        if len(state.triplet_ids) != len(graph.problem.stage2_locations):
            continue
        triplets = [graph.triplet_index[idx] for idx in state.triplet_ids]
        candidate = build_candidate(graph.problem, triplets, state.triplet_ids, state.geometry_sum, state.constraint_sum, ("chain_mode=unordered_set",))
        results.append(candidate)
    results.sort(key=lambda item: item.score_total, reverse=True)
    return results[: graph.problem.config.top_k_results]
