"""
Bar Path & Joint Trajectory Tracker for Biomechanical Movement Analysis.
Tracks 2D trajectory of barbell/wrists/joints, assesses verticality deviation,
and draws animated visual feedback onto workout video feeds.
"""

from collections import deque
from typing import Dict, List, Optional, Tuple
import cv2
import numpy as np


class BarPathTracker:
    """Tracks continuous 2D motion path of a joint or barbell endpoint."""

    def __init__(self, max_points: int = 60, line_color: Tuple[int, int, int] = (0, 255, 255), thickness: int = 2):
        self.max_points = max_points
        self.line_color = line_color
        self.thickness = thickness
        self.points: deque = deque(maxlen=max_points)
        self.active_rep_points: List[Tuple[int, int]] = []
        self.rep_trajectories: List[List[Tuple[int, int]]] = []

    def update(self, pt: Optional[Tuple[int, int]]) -> None:
        """Add a new pixel coordinate (x, y) to the current trajectory path."""
        if pt is not None and pt[0] > 0 and pt[1] > 0:
            self.points.append(pt)
            self.active_rep_points.append(pt)

    def mark_rep_boundary(self) -> None:
        """Mark end of a repetition and store complete trajectory for analytics."""
        if len(self.active_rep_points) >= 5:
            self.rep_trajectories.append(list(self.active_rep_points))
        self.active_rep_points = []

    def reset(self) -> None:
        """Clear all active and historical trajectories."""
        self.points.clear()
        self.active_rep_points.clear()
        self.rep_trajectories.clear()

    def compute_metrics(self) -> Dict[str, float]:
        """
        Calculate bar path biomechanics:
        - horizontal_drift: standard deviation of X coordinates
        - vertical_travel: max(Y) - min(Y)
        - verticality_index: 0 to 100% (100% is purely vertical travel)
        """
        pts = list(self.points)
        if len(pts) < 4:
            return {
                "horizontal_drift_px": 0.0,
                "vertical_travel_px": 0.0,
                "verticality_index": 100.0,
                "smoothness": 100.0,
            }

        xs = np.array([p[0] for p in pts], dtype=np.float32)
        ys = np.array([p[1] for p in pts], dtype=np.float32)

        x_span = float(np.ptp(xs))
        y_span = float(np.ptp(ys))
        x_std = float(np.std(xs))

        # Verticality index: penalize excessive horizontal drift relative to vertical travel
        if y_span > 10.0:
            drift_ratio = min(1.0, x_span / y_span)
            verticality = max(0.0, 100.0 * (1.0 - drift_ratio))
        else:
            verticality = 100.0

        # Path jitter smoothness
        diffs = np.linalg.norm(np.diff(np.column_stack([xs, ys]), axis=0), axis=1)
        smoothness = max(0.0, min(100.0, 100.0 - float(np.std(diffs) if len(diffs) > 1 else 0.0)))

        return {
            "horizontal_drift_px": round(x_std, 1),
            "vertical_travel_px": round(y_span, 1),
            "verticality_index": round(verticality, 1),
            "smoothness": round(smoothness, 1),
        }

    def draw(self, frame: np.ndarray, show_vertical_guide: bool = True) -> np.ndarray:
        """Draw gradient trajectory line and current tracker marker."""
        pts = list(self.points)
        n = len(pts)
        if n < 2:
            return frame

        # Draw trajectory with alpha-fading neon trail
        for i in range(1, n):
            alpha = (i / n)
            # Interpolate color or adjust thickness
            thick = max(1, int(self.thickness * alpha + 1))
            color = (
                int(self.line_color[0] * alpha),
                int(self.line_color[1] * alpha),
                int(self.line_color[2] * alpha),
            )
            cv2.line(frame, pts[i - 1], pts[i], color, thick, cv2.LINE_AA)

        # Highlight current head/marker
        head_pt = pts[-1]
        cv2.circle(frame, head_pt, 5, (0, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(frame, head_pt, 8, (255, 255, 255), 1, cv2.LINE_AA)

        # Draw vertical reference axis if requested
        if show_vertical_guide and n >= 5:
            xs = [p[0] for p in pts]
            mean_x = int(np.mean(xs))
            min_y = min(p[1] for p in pts) - 10
            max_y = max(p[1] for p in pts) + 10
            cv2.line(frame, (mean_x, min_y), (mean_x, max_y), (100, 100, 100), 1, cv2.LINE_4)

        return frame
