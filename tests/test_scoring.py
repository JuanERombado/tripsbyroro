import unittest

from roamy_solver.models import Location, ProblemBundle, SolveConfig, Triplet
from roamy_solver.scoring import build_candidate


class ScoringTests(unittest.TestCase):
    def test_missing_symbol_map_does_not_crash(self):
        config = SolveConfig(
            node_universe="synthetic",
            pair_source="none",
            pair_policy="ignore_pairs",
            geometry_mode="ranked_with_soft_tolerance",
            tolerance_km=5.0,
            max_triplets_per_stage2=5,
            require_between=True,
            enforce_midpoint_bias=False,
            group_order=("car",),
            chain_mode="path",
            enforce_cycle_close=False,
            forbid_stage2_reuse=True,
            decode_modes=("right", "left", "shared"),
            beam_width=5,
            exact_search_threshold=10,
            top_k_results=5,
            geometry_weights={},
            score_weights={"geometry": 0.35, "pair": 0.2, "language": 0.35, "constraints": 0.1},
        )
        stage1 = {
            "A": Location("A", "A", "A", "synthetic", None, 0.0, 0.0, None),
            "B": Location("B", "B", "B", "synthetic", None, 0.0, 1.0, None),
        }
        stage2 = {"M1": Location("M1", "M1", "M1", "synthetic", "car", 0.0, 0.5, None)}
        problem = ProblemBundle(config, stage1, stage2, [], set(), tuple(), {"stage2_mode_counts": {"car": 1}})
        triplet = Triplet("A", "M1", "B", "car", 0.0, 0.5, 1.0, 0.5, 0.5, 0.0, 1.0)
        candidate = build_candidate(problem, [triplet], (0,), 1.0, 0.0, tuple())
        self.assertEqual(candidate.left_symbol_stream, "_")
        self.assertIsInstance(candidate.score_total, float)


if __name__ == "__main__":
    unittest.main()
