"""
Unit tests for BarPathTracker and RepBiomechanicsScorer.
"""

import unittest
import numpy as np
from bar_path_tracker import BarPathTracker
from rep_scorer import RepBiomechanicsScorer


class TestEnhancements(unittest.TestCase):
    def test_bar_path_tracker_initialization(self):
        tracker = BarPathTracker(max_points=30)
        self.assertEqual(tracker.max_points, 30)
        self.assertEqual(len(tracker.points), 0)
        metrics = tracker.compute_metrics()
        self.assertEqual(metrics["verticality_index"], 100.0)

    def test_bar_path_tracker_motion_and_metrics(self):
        tracker = BarPathTracker(max_points=50)
        # Simulate a clean vertical barbell path (down and up)
        for y in range(100, 300, 10):
            tracker.update((320, y))
        for y in range(300, 100, -10):
            tracker.update((320, y))

        metrics = tracker.compute_metrics()
        self.assertGreaterEqual(metrics["vertical_travel_px"], 190.0)
        self.assertEqual(metrics["horizontal_drift_px"], 0.0)
        self.assertEqual(metrics["verticality_index"], 100.0)

        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        drawn = tracker.draw(frame)
        self.assertEqual(drawn.shape, (480, 640, 3))

    def test_rep_scorer_calculation(self):
        scorer = RepBiomechanicsScorer("Squat")
        rep_1 = scorer.score_rep(
            rep_number=1,
            peak_angle=85.0,
            target_angle_range=(75.0, 95.0),
            duration_sec=2.4,
            target_duration_range=(1.5, 3.5),
            stability_metric=95.0,
        )

        self.assertGreaterEqual(rep_1.total_score, 85.0)
        self.assertIn(rep_1.grade, ["A", "A+"])
        self.assertIn("Optimal range of motion achieved.", rep_1.feedback)

        summary = scorer.get_summary_statistics()
        self.assertEqual(summary["total_reps"], 1)
        self.assertEqual(summary["average_score"], rep_1.total_score)


if __name__ == "__main__":
    unittest.main()

