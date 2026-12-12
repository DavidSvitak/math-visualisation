from manim import *
import numpy as np


def make_annotated_image():
    # Parameters
    A = 1.8
    k = 1.0
    b = -0.8
    D = 0.7

    # Derived quantities
    phase_shift = -b / k
    first_peak_x = phase_shift
    period = 2 * np.pi / k
    peak_y = A + D
    midline_y = D
    lower_y = D - A

    # Axes
    axes = Axes(
        x_range=[-2 * np.pi, 2 * np.pi, np.pi / 2],
        y_range=[-2.5, 3.5, 1],
        x_length=11,
        y_length=5.5,
        tips=False,
        axis_config={"include_numbers": False},
    ).shift(DOWN * 0.2)

    x_label = MathTex("x").scale(0.8).next_to(axes.x_axis, RIGHT, buff=0.15)
    y_label = MathTex("y").scale(0.8).next_to(axes.y_axis, UP, buff=0.15)

    # Function graph
    graph = axes.plot(
        lambda x: A * np.cos(k * x + b) + D,
        x_range=[-2 * np.pi, 2 * np.pi],
        color=BLUE,
        stroke_width=4,
    )

    # Equation in corner
    eq = MathTex(r"f(x)=A\cos(kx+b)+D").scale(0.9).to_corner(UR).shift(LEFT * 0.3 + DOWN * 0.2)
    eq_box = SurroundingRectangle(eq, buff=0.18, corner_radius=0.08, color=GRAY, stroke_width=1.5)

    # Dashed amplitude bounds
    upper_line = DashedLine(
        axes.c2p(-2 * np.pi, peak_y),
        axes.c2p(2 * np.pi, peak_y),
        dash_length=0.12,
        color=GRAY,
    )
    lower_line = DashedLine(
        axes.c2p(-2 * np.pi, lower_y),
        axes.c2p(2 * np.pi, lower_y),
        dash_length=0.12,
        color=GRAY,
    )

    # Midline
    midline = DashedLine(
        axes.c2p(-2 * np.pi, midline_y),
        axes.c2p(2 * np.pi, midline_y),
        dash_length=0.08,
        color=LIGHT_GRAY,
    )

    # A arrow: from midline to upper bound
    A_arrow = DoubleArrow(
        axes.c2p(2.4, midline_y),
        axes.c2p(2.4, peak_y),
        buff=0,
        stroke_width=3,
        color=YELLOW,
        tip_length=0.16,
    )
    A_label = MathTex("A", color=YELLOW).scale(0.9).next_to(A_arrow, RIGHT, buff=0.12)

    # D arrow: from y=0 to midline
    D_arrow = DoubleArrow(
        axes.c2p(-5.3, 0),
        axes.c2p(-5.3, midline_y),
        buff=0,
        stroke_width=3,
        color=GREEN,
        tip_length=0.16,
    )
    D_label = MathTex("D", color=GREEN).scale(0.9).next_to(D_arrow, LEFT, buff=0.12)

    # Phase shift arrow: from x=0 to first peak
    phase_arrow = DoubleArrow(
        axes.c2p(0, -2.0),
        axes.c2p(first_peak_x, -2.0),
        buff=0,
        stroke_width=3,
        color=RED,
        tip_length=0.16,
    )
    phase_label = MathTex(r"-\frac{b}{k}", color=RED).scale(0.9).next_to(phase_arrow, DOWN, buff=0.12)

    # Period line: between two neighbouring peaks
    period_line = Line(
        axes.c2p(first_peak_x - period, peak_y),
        axes.c2p(first_peak_x, peak_y),
        color=TEAL,
        stroke_width=6,
    )
    period_label = MathTex(r"T = \frac{2\pi}{k}", color=TEAL).scale(0.9).next_to(period_line, UP, buff=0.12)

    # Helper guides
    peak_guide = DashedLine(
        axes.c2p(first_peak_x, -2.0),
        axes.c2p(first_peak_x, peak_y),
        dash_length=0.08,
        color=RED_E,
    )
    zero_guide = DashedLine(
        axes.c2p(0, -2.0),
        axes.c2p(0, 0),
        dash_length=0.08,
        color=RED_E,
    )

    # Mark important points
    peak_dot = Dot(axes.c2p(first_peak_x, peak_y), color=RED)
    mid_dot = Dot(axes.c2p(0, midline_y), color=GREEN)

    # Optional labels
    amp_text = Text("amplituda", font_size=24, color=YELLOW).next_to(A_label, RIGHT, buff=0.15)
    shift_text = Text("svislý posun", font_size=24, color=GREEN).next_to(D_label, DOWN, buff=0.3)
    phase_text = Text("fázový posun", font_size=24, color=RED).next_to(phase_label, RIGHT, buff=0.15)

    return VGroup(
        axes, x_label, y_label,
        graph,
        upper_line, lower_line, midline,
        A_arrow, A_label, amp_text,
        D_arrow, D_label, shift_text,
        phase_arrow, phase_label, phase_text,
        period_line, period_label,
        peak_guide, zero_guide,
        peak_dot, mid_dot,
        eq_box, eq,
    )


class CosineAnnotatedImage(Scene):
    def construct(self):
        self.add(make_annotated_image())
