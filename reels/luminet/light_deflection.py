"""Schematic animation of light-ray deflection by a black hole.

Render with:
    manim -pqh reels/luminet/light_deflection.py LightDeflectionScene
"""

import math
from bisect import bisect_right

from manim import (
    BLACK,
    WHITE,
    Circle,
    MovingCameraScene,
    ParametricFunction,
    ValueTracker,
    VMobject,
    linear,
)


class LightDeflectionScene(MovingCameraScene):
    """Three parallel rays passing, bending around, or spiraling into a black hole."""

    TOTAL_DURATION = 7.0
    BACKGROUND_COLOR = WHITE
    RAY_COLOR = BLACK
    BLACK_HOLE_COLOR = BLACK
    RAY_STROKE_WIDTH = 9.0

    BLACK_HOLE_RADIUS = 0.82
    RAY_START_X = -6.7
    RAY_END_X = 6.7

    OUTER_RAY_Y = 2.4
    OUTER_BEND_START_X = -1.2
    OUTER_BEND_WIDTH = 2.8
    OUTER_EXIT_SLOPE = 0.18

    MIDDLE_RAY_Y = 1.65
    MIDDLE_BEND_START_X = -1.2
    MIDDLE_BEND_WIDTH = 2.6
    MIDDLE_EXIT_SLOPE = 0.55

    INNER_ENTRY_Y = 1.2
    INNER_SPIRAL_TURNS = 1.12
    INNER_TERMINAL_RADIUS = 0.24
    INNER_SPIRAL_RADIAL_POWER = 2.0
    INNER_INCOMING_FRACTION = 0.42
    ARC_LENGTH_SAMPLES = 1000

    def construct(self):
        self.camera.background_color = self.BACKGROUND_COLOR

        paths = [
            self.make_bending_path(
                self.OUTER_RAY_Y,
                self.OUTER_BEND_START_X,
                self.OUTER_BEND_WIDTH,
                self.OUTER_EXIT_SLOPE,
            ),
            self.make_bending_path(
                self.MIDDLE_RAY_Y,
                self.MIDDLE_BEND_START_X,
                self.MIDDLE_BEND_WIDTH,
                self.MIDDLE_EXIT_SLOPE,
            ),
            self.make_spiral_path(),
        ]
        arc_lengths = [self.arc_length_lookup(path) for path in paths]
        scene_speed = (
            max(cumulative[-1] for _, cumulative in arc_lengths)
            / self.TOTAL_DURATION
        )
        elapsed = ValueTracker(0)
        rays = []

        for path, (proportions, cumulative) in zip(paths, arc_lengths):
            ray = VMobject()
            ray.set_stroke(
                color=self.RAY_COLOR,
                width=self.RAY_STROKE_WIDTH,
            )

            def update_ray(
                mob,
                path=path,
                proportions=proportions,
                cumulative=cumulative,
            ):
                distance = min(
                    elapsed.get_value() * scene_speed,
                    cumulative[-1],
                )
                path_proportion = self.path_proportion_at_distance(
                    distance, proportions, cumulative
                )
                mob.pointwise_become_partial(path, 0, path_proportion)

            ray.add_updater(update_ray)
            rays.append(ray)
            self.add(ray)

        black_hole = Circle(
            radius=self.BLACK_HOLE_RADIUS,
            color=self.BLACK_HOLE_COLOR,
            fill_color=self.BLACK_HOLE_COLOR,
            fill_opacity=1,
            stroke_width=0,
        )
        self.add(black_hole)

        self.play(
            elapsed.animate.set_value(self.TOTAL_DURATION),
            run_time=self.TOTAL_DURATION,
            rate_func=linear,
        )

        for ray in rays:
            ray.clear_updaters()

    def arc_length_lookup(self, path):
        """Map Bézier parameter proportions to cumulative path distance."""
        proportions = [
            index / self.ARC_LENGTH_SAMPLES
            for index in range(self.ARC_LENGTH_SAMPLES + 1)
        ]
        points = [
            self.point_at_curve_proportion(path, value)
            for value in proportions
        ]
        cumulative = [0.0]
        for start, end in zip(points, points[1:]):
            cumulative.append(cumulative[-1] + math.dist(start, end))
        return proportions, cumulative

    @staticmethod
    def point_at_curve_proportion(path, proportion):
        """Sample the parameter used by VMobject.pointwise_become_partial."""
        if proportion >= 1:
            return path.get_end()

        curve_position = proportion * path.get_num_curves()
        curve_index = int(curve_position)
        curve_progress = curve_position - curve_index
        return path.get_nth_curve_function(curve_index)(curve_progress)

    @staticmethod
    def path_proportion_at_distance(distance, proportions, cumulative):
        """Convert distance along a path to the proportion used by Manim's partial draw."""
        if distance <= 0:
            return 0.0
        if distance >= cumulative[-1]:
            return 1.0

        upper = bisect_right(cumulative, distance)
        lower = upper - 1
        segment_length = cumulative[upper] - cumulative[lower]
        segment_progress = (distance - cumulative[lower]) / segment_length
        return proportions[lower] + segment_progress * (
            proportions[upper] - proportions[lower]
        )

    def make_bending_path(self, initial_y, bend_start_x, bend_width, exit_slope):
        """Create a horizontal ray whose slope smoothly changes after its encounter."""
        bend_end_x = bend_start_x + bend_width

        def point(t):
            x = self.RAY_START_X + t * (self.RAY_END_X - self.RAY_START_X)
            u = max(0.0, min(1.0, (x - bend_start_x) / bend_width))
            integrated_slope = bend_width * (u**3 - 0.5 * u**4)
            if x > bend_end_x:
                integrated_slope += x - bend_end_x
            y = initial_y - exit_slope * integrated_slope
            return (x, y, 0)

        return ParametricFunction(point, t_range=(0, 1), use_smoothing=True)

    def make_spiral_path(self):
        """Join the horizontal approach smoothly to a tightening inward spiral."""
        phase = 2 * math.pi * self.INNER_SPIRAL_TURNS
        entry_radius = self.INNER_ENTRY_Y
        start_angle = math.pi / 2
        entry_x = entry_radius * math.cos(start_angle)
        entry_y = entry_radius * math.sin(start_angle)

        def point(t):
            if t <= self.INNER_INCOMING_FRACTION:
                u = t / self.INNER_INCOMING_FRACTION
                x = self.RAY_START_X + u * (entry_x - self.RAY_START_X)
                return (x, entry_y, 0)

            progress = (t - self.INNER_INCOMING_FRACTION) / (
                1 - self.INNER_INCOMING_FRACTION
            )
            radial_progress = progress**self.INNER_SPIRAL_RADIAL_POWER
            radius = entry_radius + (
                self.INNER_TERMINAL_RADIUS - entry_radius
            ) * radial_progress
            angle = start_angle - phase * progress
            return (
                radius * math.cos(angle),
                radius * math.sin(angle),
                0,
            )

        return ParametricFunction(point, t_range=(0, 1), use_smoothing=True)