"""
Quantitative Biomechanical Repetition Scorer.
Computes comprehensive 0-100 form quality scores per repetition
by evaluating range-of-motion, eccentric/concentric tempo, and joint stability.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import numpy as np


@dataclass
class RepetitionScore:
    rep_number: int
    exercise_name: str
    total_score: float  # 0 to 100
    rom_score: float    # 0 to 40
    tempo_score: float  # 0 to 30
    stability_score: float  # 0 to 30
    grade: str          # A+, A, B, C, D
    duration_sec: float
    feedback: List[str] = field(default_factory=list)


class RepBiomechanicsScorer:
    """Evaluates form quality across individual repetitions."""

    def __init__(self, exercise_name: str = "Exercise"):
        self.exercise_name = exercise_name
        self.history: List[RepetitionScore] = []

    def score_rep(
        self,
        rep_number: int,
        peak_angle: float,
        target_angle_range: tuple = (70.0, 100.0),
        duration_sec: float = 2.5,
        target_duration_range: tuple = (1.5, 4.0),
        stability_metric: float = 90.0,
    ) -> RepetitionScore:
        """
        Compute multi-factor biomechanical score for a completed rep.
        """
        feedback = []

        # 1. ROM Score (0 - 40 pts)
        min_target, max_target = target_angle_range
        if min_target <= peak_angle <= max_target:
            rom_score = 40.0
            feedback.append("Optimal range of motion achieved.")
        elif peak_angle < min_target:
            overshoot = min_target - peak_angle
            rom_score = max(10.0, 40.0 - (overshoot * 0.8))
            feedback.append("Slightly deeper than target angle.")
        else:
            shortfall = peak_angle - max_target
            rom_score = max(5.0, 40.0 - (shortfall * 1.5))
            feedback.append("Rep incomplete: increase depth/flexion.")

        # 2. Tempo & Cadence Score (0 - 30 pts)
        min_dur, max_dur = target_duration_range
        if min_dur <= duration_sec <= max_dur:
            tempo_score = 30.0
        elif duration_sec < min_dur:
            tempo_score = max(10.0, 30.0 - (min_dur - duration_sec) * 12.0)
            feedback.append("Rep too rushed: slow down the eccentric phase.")
        else:
            tempo_score = max(15.0, 30.0 - (duration_sec - max_dur) * 4.0)
            feedback.append("Good deliberate tempo, watch out for stalling.")

        # 3. Postural Stability Score (0 - 30 pts)
        # Normalized stability metric (0-100 scale input mapped to 30 pts)
        stability_score = max(0.0, min(30.0, (stability_metric / 100.0) * 30.0))
        if stability_metric < 70.0:
            feedback.append("Excessive joint sway detected: stabilize your core.")

        total = round(rom_score + tempo_score + stability_score, 1)

        # Grade calculation
        if total >= 92.0:
            grade = "A+"
        elif total >= 82.0:
            grade = "A"
        elif total >= 70.0:
            grade = "B"
        elif total >= 55.0:
            grade = "C"
        else:
            grade = "D"

        rep_score = RepetitionScore(
            rep_number=rep_number,
            exercise_name=self.exercise_name,
            total_score=total,
            rom_score=round(rom_score, 1),
            tempo_score=round(tempo_score, 1),
            stability_score=round(stability_score, 1),
            grade=grade,
            duration_sec=round(duration_sec, 2),
            feedback=feedback,
        )
        self.history.append(rep_score)
        return rep_score

    def get_summary_statistics(self) -> Dict[str, float]:
        """Aggregate statistical performance across the workout session."""
        if not self.history:
            return {
                "total_reps": 0,
                "average_score": 0.0,
                "best_score": 0.0,
                "consistency_pct": 100.0,
            }

        scores = [r.total_score for r in self.history]
        std_dev = float(np.std(scores))
        consistency = max(0.0, 100.0 - (std_dev * 2.0))

        return {
            "total_reps": len(self.history),
            "average_score": round(float(np.mean(scores)), 1),
            "best_score": round(max(scores), 1),
            "consistency_pct": round(consistency, 1),
        }
