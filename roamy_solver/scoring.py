from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

from .models import DecodeCandidate, ProblemBundle, Triplet, ROOT


def _load_quadgrams() -> dict[str, float]:
    path = ROOT / "data/solver/english_quadgrams.tsv"
    entries: dict[str, float] = {}
    total = 0.0
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines()[1:]:
            if not line.strip():
                continue
            gram, count = line.split("\t", 1)
            value = float(count)
            entries[gram] = value
            total += value
    if not entries:
        entries = {"TION": 1.0, "THER": 0.9, "THAT": 0.8, "WITH": 0.8}
        total = sum(entries.values())
    floor = math.log10(0.01 / total)
    return {key: math.log10(value / total) for key, value in entries.items()} | {"__floor__": floor}


@lru_cache(maxsize=1)
def quadgrams() -> dict[str, float]:
    return _load_quadgrams()


@lru_cache(maxsize=1)
def common_words() -> tuple[str, ...]:
    path = ROOT / "data/solver/english_words_top.tsv"
    if not path.exists():
        return ("THE", "AND", "OF", "TO")
    words = []
    for line in path.read_text(encoding="utf-8").splitlines()[1:]:
        word = line.strip().upper()
        if word:
            words.append(word)
    return tuple(words)


def quadgram_score(text: str) -> float:
    grams = quadgrams()
    floor = grams["__floor__"]
    cleaned = text.upper()
    if len(cleaned) < 4:
        return -10.0
    score = 0.0
    for idx in range(len(cleaned) - 3):
        score += grams.get(cleaned[idx : idx + 4], floor)
    return score


def dictionary_score(text: str) -> float:
    words = common_words()
    if not text:
        return 0.0
    score = 0.0
    for word in words:
        if len(word) > 2 and word in text:
            score += len(word) / max(len(text), 1)
    return score


def sanity_score(text: str) -> float:
    if not text:
        return -1.0
    vowels = sum(1 for ch in text if ch in "AEIOUY")
    ratio = vowels / max(len(text), 1)
    repeated_penalty = sum(1 for idx in range(1, len(text)) if text[idx] == text[idx - 1]) / max(len(text), 1)
    rare_penalty = 0.0
    for rare in ("JQ", "QJ", "ZX", "XQ", "VV"):
        rare_penalty += text.count(rare) * 0.5
    return max(0.0, 1.0 - abs(ratio - 0.38) - repeated_penalty - rare_penalty)


def score_stream(text: str) -> float:
    return quadgram_score(text) + (dictionary_score(text) * 10.0) + sanity_score(text)


def _symbol(location_symbol: str | None) -> str:
    return (location_symbol or "_")[:1]


def decode_streams(problem: ProblemBundle, triplets: list[Triplet]) -> tuple[str, str, str]:
    left = "".join(_symbol(problem.stage1_locations[item.left_id].symbol_key) for item in triplets)
    right = "".join(_symbol(problem.stage1_locations[item.right_id].symbol_key) for item in triplets)
    if not triplets:
        return left, right, ""
    shared_symbols = [_symbol(problem.stage1_locations[triplets[0].left_id].symbol_key)]
    for idx in range(1, len(triplets)):
        prev = triplets[idx - 1]
        curr = triplets[idx]
        if prev.right_id == curr.left_id:
            shared_symbols.append(_symbol(problem.stage1_locations[curr.left_id].symbol_key))
        else:
            shared_symbols.append(_symbol(problem.stage1_locations[curr.left_id].symbol_key))
    shared = "".join(shared_symbols)[: len(triplets)]
    return left, right, shared


def build_candidate(problem: ProblemBundle, triplets: list[Triplet], triplet_ids: tuple[int, ...], score_geometry: float, score_constraints: float, notes: tuple[str, ...]) -> DecodeCandidate:
    left_stream, right_stream, shared_stream = decode_streams(problem, triplets)
    projections = {
        "left": left_stream,
        "right": right_stream,
        "shared": shared_stream,
    }
    language_values = {name: score_stream(text) for name, text in projections.items() if text}
    best_projection = max(language_values, key=language_values.get) if language_values else "left"
    best_language = language_values.get(best_projection, -100.0)
    weights = problem.config.score_weights
    total = (
        weights.get("geometry", 0.35) * score_geometry
        + weights.get("pair", 0.20) * score_constraints
        + weights.get("language", 0.35) * best_language
        + weights.get("constraints", 0.10) * (1.0 if len(triplet_ids) == len(problem.stage2_locations) else 0.0)
    )
    extra_notes = notes + (f"best_projection={best_projection}",)
    return DecodeCandidate(
        triplet_ids=triplet_ids,
        left_symbol_stream=left_stream,
        right_symbol_stream=right_stream,
        shared_symbol_stream=shared_stream,
        score_total=total,
        score_geometry=score_geometry,
        score_language=best_language,
        score_constraints=score_constraints,
        notes=extra_notes,
    )
