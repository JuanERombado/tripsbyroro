from __future__ import annotations

from collections import defaultdict

from .geo_utils import endpoint_residual_km, haversine_km, is_between_on_segment, midpoint_ratio_error, cross_track_km, along_track_km
from .models import ProblemBundle, Triplet

SEED_TRIPLETS = (
    ("YELLOWKNIFE", "LASCENSION", "MONTREAL"),
    ("ACCRA", "NOVARUSSAS", "LIMA"),
    ("CAIRO", "AMBANJA", "HEARDISLAND"),
)


def _score_geometry(problem: ProblemBundle, left_id: str, mid_id: str, right_id: str, between: bool) -> tuple[float, dict[str, float], bool]:
    left = problem.stage1_locations[left_id]
    mid = problem.stage2_locations[mid_id]
    right = problem.stage1_locations[right_id]
    a = (left.lat, left.lon)
    b = (mid.lat, mid.lon)
    c = (right.lat, right.lon)

    cross_km = cross_track_km(a, c, b)
    along_km = along_track_km(a, c, b)
    segment_km = haversine_km(a[0], a[1], c[0], c[1])
    left_mid_km = haversine_km(a[0], a[1], b[0], b[1])
    mid_right_km = haversine_km(b[0], b[1], c[0], c[1])
    residual_km = endpoint_residual_km(a, b, c)
    midpoint_error = midpoint_ratio_error(a, b, c)
    seeded = any(
        left.name_norm == seed_left and mid.name_norm.startswith(seed_mid) and right.name_norm == seed_right
        for seed_left, seed_mid, seed_right in SEED_TRIPLETS
    )

    weights = {
        "cross_track": problem.config.geometry_weights.get("cross_track", 0.45),
        "between": problem.config.geometry_weights.get("between", 0.25),
        "endpoint_residual": problem.config.geometry_weights.get("endpoint_residual", 0.20),
        "midpoint": problem.config.geometry_weights.get("midpoint", 0.10),
        "seed_bonus": problem.config.geometry_weights.get("seed_bonus", 0.10),
    }
    tolerance = max(problem.config.tolerance_km, 1e-6)
    penalty = 0.0
    penalty += weights["cross_track"] * (cross_km / tolerance)
    penalty += weights["endpoint_residual"] * (residual_km / max(tolerance * 2.5, 1e-6))
    penalty += weights["midpoint"] * (midpoint_error * 2.0)
    if not between:
        penalty += weights["between"] * 5.0
    score = 1.0 / (1.0 + penalty)
    if seeded:
        score += weights["seed_bonus"]
    components = {
        "cross_track_km": cross_km,
        "along_track_km": along_km,
        "segment_length_km": segment_km,
        "left_mid_km": left_mid_km,
        "mid_right_km": mid_right_km,
        "endpoint_residual_km": residual_km,
        "midpoint_ratio_error": midpoint_error,
        "geometry_score": score,
    }
    return score, components, seeded


def generate_triplets_inventory(problem: ProblemBundle) -> tuple[list[Triplet], list[Triplet]]:
    triplets_by_mid: defaultdict[str, list[Triplet]] = defaultdict(list)
    all_triplets: list[Triplet] = []
    stage1_ids = tuple(problem.stage1_locations.keys())
    for mid_id, mid in problem.stage2_locations.items():
        for left_id in stage1_ids:
            for right_id in stage1_ids:
                if left_id == right_id:
                    continue
                left = problem.stage1_locations[left_id]
                right = problem.stage1_locations[right_id]
                between = is_between_on_segment((left.lat, left.lon), (mid.lat, mid.lon), (right.lat, right.lon), problem.config.tolerance_km)
                if problem.config.require_between and not between:
                    continue
                score, components, seeded = _score_geometry(problem, left_id, mid_id, right_id, between)
                cross_km = components["cross_track_km"]
                if problem.config.geometry_mode == "hard_filter" and cross_km > problem.config.tolerance_km:
                    continue
                if problem.config.enforce_midpoint_bias and components["midpoint_ratio_error"] > 0.2:
                    continue
                triplet = Triplet(
                    left_id=left_id,
                    mid_id=mid_id,
                    right_id=right_id,
                    mode=mid.mode or "unknown",
                    cross_track_km=components["cross_track_km"],
                    along_track_km=components["along_track_km"],
                    segment_length_km=components["segment_length_km"],
                    left_mid_km=components["left_mid_km"],
                    mid_right_km=components["mid_right_km"],
                    midpoint_ratio_error=components["midpoint_ratio_error"],
                    geometry_score=components["geometry_score"],
                    seeded_match=seeded,
                )
                triplets_by_mid[mid_id].append(triplet)
                all_triplets.append(triplet)

    pruned: list[Triplet] = []
    for mid_id, triplets in triplets_by_mid.items():
        ranked = sorted(
            triplets,
            key=lambda item: (
                -item.geometry_score,
                item.cross_track_km,
                item.midpoint_ratio_error,
                item.left_id,
                item.right_id,
            ),
        )
        pruned.extend(ranked[: problem.config.max_triplets_per_stage2])
    pruned = sorted(pruned, key=lambda item: (item.mode, item.mid_id, -item.geometry_score, item.left_id, item.right_id))
    all_triplets = sorted(all_triplets, key=lambda item: (item.mode, item.mid_id, -item.geometry_score, item.left_id, item.right_id))
    return all_triplets, pruned


def generate_triplets(problem: ProblemBundle) -> list[Triplet]:
    _, pruned = generate_triplets_inventory(problem)
    return pruned
