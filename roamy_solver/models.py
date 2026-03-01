from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Location:
    id: str
    name_raw: str
    name_norm: str
    source_family: str
    mode: str | None
    lat: float
    lon: float
    symbol_key: str | None


@dataclass(frozen=True)
class Pair:
    pair_id: str
    left_id: str | None
    right_id: str | None
    left_name_norm: str | None
    right_name_norm: str | None
    pair_kind: str


@dataclass(frozen=True)
class Triplet:
    left_id: str
    mid_id: str
    right_id: str
    mode: str
    cross_track_km: float
    along_track_km: float
    segment_length_km: float
    left_mid_km: float
    mid_right_km: float
    midpoint_ratio_error: float
    geometry_score: float
    seeded_match: bool = False


@dataclass(frozen=True)
class DecodeCandidate:
    triplet_ids: tuple[int, ...]
    left_symbol_stream: str
    right_symbol_stream: str
    shared_symbol_stream: str
    score_total: float
    score_geometry: float
    score_language: float
    score_constraints: float
    notes: tuple[str, ...]


@dataclass(frozen=True)
class SolveConfig:
    node_universe: str
    pair_source: str
    pair_policy: str
    geometry_mode: str
    tolerance_km: float
    max_triplets_per_stage2: int
    require_between: bool
    enforce_midpoint_bias: bool
    group_order: tuple[str, ...]
    chain_mode: str
    enforce_cycle_close: bool
    forbid_stage2_reuse: bool
    decode_modes: tuple[str, ...]
    beam_width: int
    exact_search_threshold: int
    top_k_results: int
    geometry_weights: dict[str, float] = field(default_factory=dict)
    score_weights: dict[str, float] = field(default_factory=dict)

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> "SolveConfig":
        payload = dict(data)
        payload["group_order"] = tuple(payload.get("group_order", ()))
        payload["decode_modes"] = tuple(payload.get("decode_modes", ()))
        payload.setdefault("geometry_weights", {})
        payload.setdefault("score_weights", {})
        return cls(**payload)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ProblemBundle:
    config: SolveConfig
    stage1_locations: dict[str, Location]
    stage2_locations: dict[str, Location]
    pairs: list[Pair]
    pair_lookup: set[tuple[str, str]]
    missing_coordinates: tuple[str, ...]
    metadata: dict[str, Any]


@dataclass(frozen=True)
class GraphBundle:
    problem: ProblemBundle
    triplets: list[Triplet]
    triplet_index: dict[int, Triplet]
    adjacency: dict[str, list[int]]
    incoming: dict[str, list[int]]
    mid_to_bit: dict[str, int]
    mode_to_triplets: dict[str, tuple[int, ...]]
    metadata: dict[str, Any]


ROOT = Path(__file__).resolve().parents[1]
