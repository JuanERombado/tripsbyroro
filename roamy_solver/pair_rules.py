from __future__ import annotations

from dataclasses import dataclass

from .models import Pair


@dataclass(frozen=True)
class PairEvaluation:
    allowed: bool
    score_bonus: float
    note: str


def evaluate_pair(left_id: str, right_id: str, pair_lookup: set[tuple[str, str]], policy: str) -> PairEvaluation:
    match = (left_id, right_id) in pair_lookup or (right_id, left_id) in pair_lookup
    if policy == "ignore_pairs":
        return PairEvaluation(True, 0.0, "pairs ignored")
    if policy == "strict_pairs_only":
        return PairEvaluation(match, 1.0 if match else -1.0, "strict pair match" if match else "strict pair miss")
    if policy == "pairs_as_score_bonus":
        return PairEvaluation(True, 1.0 if match else 0.0, "pair bonus" if match else "no pair bonus")
    if policy == "prefer_pairs_but_allow_nonpair_fallback":
        return PairEvaluation(True, 1.0 if match else -0.15, "preferred pair match" if match else "fallback non-pair")
    return PairEvaluation(True, 0.0, "unknown policy")


def build_pair_lookup(pairs: list[Pair]) -> set[tuple[str, str]]:
    lookup: set[tuple[str, str]] = set()
    for pair in pairs:
        if pair.left_id and pair.right_id:
            lookup.add((pair.left_id, pair.right_id))
    return lookup
