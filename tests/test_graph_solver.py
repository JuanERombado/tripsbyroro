import unittest

from roamy_solver.graph_solver import build_graph, solve_graph
from roamy_solver.models import Location, Pair, ProblemBundle, SolveConfig, Triplet


class GraphSolverTests(unittest.TestCase):
    def _problem(self) -> ProblemBundle:
        config = SolveConfig(
            node_universe="synthetic",
            pair_source="none",
            pair_policy="ignore_pairs",
            geometry_mode="ranked_with_soft_tolerance",
            tolerance_km=5.0,
            max_triplets_per_stage2=5,
            require_between=True,
            enforce_midpoint_bias=False,
            group_order=("car", "horse", "plane"),
            chain_mode="path",
            enforce_cycle_close=False,
            forbid_stage2_reuse=True,
            decode_modes=("right", "left", "shared"),
            beam_width=20,
            exact_search_threshold=100,
            top_k_results=10,
            geometry_weights={},
            score_weights={"geometry": 0.35, "pair": 0.2, "language": 0.35, "constraints": 0.1},
        )
        stage1 = {
            "A": Location("A", "A", "A", "synthetic", None, 0.0, 0.0, "T"),
            "B": Location("B", "B", "B", "synthetic", None, 0.0, 1.0, "H"),
            "C": Location("C", "C", "C", "synthetic", None, 0.0, 2.0, "I"),
            "D": Location("D", "D", "D", "synthetic", None, 0.0, 3.0, "S"),
            "E": Location("E", "E", "E", "synthetic", None, 0.0, 4.0, "A"),
        }
        stage2 = {
            "M1": Location("M1", "M1", "M1", "synthetic", "car", 0.0, 0.5, None),
            "M2": Location("M2", "M2", "M2", "synthetic", "car", 0.0, 1.5, None),
            "M3": Location("M3", "M3", "M3", "synthetic", "horse", 0.0, 2.5, None),
            "M4": Location("M4", "M4", "M4", "synthetic", "plane", 0.0, 3.5, None),
        }
        metadata = {"stage2_mode_counts": {"car": 2, "horse": 1, "plane": 1}}
        return ProblemBundle(config, stage1, stage2, [], set(), tuple(), metadata)

    def test_path_solver_finds_complete_chain(self):
        problem = self._problem()
        triplets = [
            Triplet("A", "M1", "B", "car", 0.0, 0.5, 1.0, 0.5, 0.5, 0.0, 1.0),
            Triplet("B", "M2", "C", "car", 0.0, 0.5, 1.0, 0.5, 0.5, 0.0, 1.0),
            Triplet("C", "M3", "D", "horse", 0.0, 0.5, 1.0, 0.5, 0.5, 0.0, 1.0),
            Triplet("D", "M4", "E", "plane", 0.0, 0.5, 1.0, 0.5, 0.5, 0.0, 1.0),
        ]
        graph = build_graph(triplets, problem.config, problem)
        results = solve_graph(graph, problem.config)
        self.assertTrue(results)
        self.assertEqual(len(results[0].triplet_ids), 4)


if __name__ == "__main__":
    unittest.main()
