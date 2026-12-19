__manim__ = "render"

from manim import *
import numpy as np


# Colors
CIRCLE_COLOR = GREEN
HORIZONTAL_COLOR = BLUE
VERTICAL_COLOR = RED
X_AXIS_COLOR = GREEN
Y_AXIS_COLOR = RED
GRAPH_COLOR = YELLOW
POINT_COLOR = WHITE

# Sizes and positions
BIG_RADIUS = 2.5
SMALL_RADIUS = 1.4
DOT_RADIUS = 0.08
ANGLE_RADIUS = 0.5
CIRCLE_CENTER = LEFT * 5.2
AXES_ORIGIN = LEFT * 2.9
TABLE_CORNER = LEFT * 6.6 + UP * 3.7

# Table values: x axis values (written in radians), sin(x) values
TABLE_VALUES = [
    (0, r"0", r"0"),
    (1 / 6, r"\frac{\pi}{6}", r"\frac{1}{2}"),
    (1 / 4, r"\frac{\pi}{4}", r"\frac{\sqrt{2}}{2}"),
    (1 / 3, r"\frac{\pi}{3}", r"\frac{\sqrt{3}}{2}"),
    (1 / 2, r"\frac{\pi}{2}", r"1"),
    (2 / 3, r"\frac{2\pi}{3}", r"\frac{\sqrt{3}}{2}"),
    (3 / 4, r"\frac{3\pi}{4}", r"\frac{\sqrt{2}}{2}"),
    (5 / 6, r"\frac{5\pi}{6}", r"\frac{1}{2}"),
    (1, r"\pi", r"0"),
    (7 / 6, r"\frac{7\pi}{6}", r"-\frac{1}{2}"),
    (5 / 4, r"\frac{5\pi}{4}", r"-\frac{\sqrt{2}}{2}"),
    (4 / 3, r"\frac{4\pi}{3}", r"-\frac{\sqrt{3}}{2}"),
    (3 / 2, r"\frac{3\pi}{2}", r"-1"),
    (5 / 3, r"\frac{5\pi}{3}", r"-\frac{\sqrt{3}}{2}"),
    (7 / 4, r"\frac{7\pi}{4}", r"-\frac{\sqrt{2}}{2}"),
    (11 / 6, r"\frac{11\pi}{6}", r"-\frac{1}{2}"),
    (2, r"2\pi", r"0"),
]

# Seconds for one turn of the radius, the stops are not counted
TURN_TIME = 16


def circle_point(angle, radius=SMALL_RADIUS, center=CIRCLE_CENTER):
    # Point at the given angle, on the small circle or on another circle
    return center + radius * np.array([np.cos(angle), np.sin(angle), 0])


def make_unit_circle(radius=SMALL_RADIUS, center=CIRCLE_CENTER):
    # Circle
    circle = Circle(radius=radius, color=CIRCLE_COLOR, stroke_width=4).move_to(center)

    # Horizontal and vertical line through the centre
    h_line = Line(
        center + LEFT * radius,
        center + RIGHT * radius,
        color=HORIZONTAL_COLOR,
        stroke_width=4,
    )
    v_line = Line(
        center + DOWN * radius,
        center + UP * radius,
        color=VERTICAL_COLOR,
        stroke_width=4,
    )

    return VGroup(circle, h_line, v_line)


def make_sine_axes():
    # Axes, one unit is as long as the radius of the small circle
    axes = Axes(
        x_range=[0, 2 * np.pi, np.pi / 2],
        y_range=[-1, 1, 1],
        x_length=2 * np.pi * SMALL_RADIUS,
        y_length=2 * SMALL_RADIUS,
        tips=False,
        axis_config={"include_numbers": False, "stroke_width": 3},
        x_axis_config={"color": X_AXIS_COLOR},
        y_axis_config={"color": Y_AXIS_COLOR},
    )
    axes.shift(AXES_ORIGIN - axes.c2p(0, 0))

    x_label = MathTex("x", color=X_AXIS_COLOR).scale(0.8).next_to(axes.x_axis, RIGHT, buff=0.2)
    y_label = MathTex("y", color=Y_AXIS_COLOR).scale(0.8).next_to(axes.y_axis, UP, buff=0.15)

    # Marks on the x axis, pi and 2pi are moved a bit aside from the graph
    x_ticks = VGroup(
        MathTex(r"\frac{\pi}{2}").scale(0.6).next_to(axes.c2p(np.pi / 2, 0), DOWN, buff=0.2),
        MathTex(r"\pi").scale(0.6).next_to(axes.c2p(np.pi, 0), DOWN, buff=0.2).shift(LEFT * 0.15),
        MathTex(r"\frac{3\pi}{2}").scale(0.6).next_to(axes.c2p(3 * np.pi / 2, 0), DOWN, buff=0.2),
        MathTex(r"2\pi").scale(0.6).next_to(axes.c2p(2 * np.pi, 0), DOWN, buff=0.2).shift(RIGHT * 0.2),
    )

    # Marks on the y axis
    y_ticks = VGroup(
        MathTex("1").scale(0.6).next_to(axes.c2p(0, 1), LEFT, buff=0.2),
        MathTex("0").scale(0.6).next_to(axes.c2p(0, 0), LEFT, buff=0.2),
        MathTex("-1").scale(0.6).next_to(axes.c2p(0, -1), LEFT, buff=0.2),
    )

    for mark in [*x_ticks, *y_ticks]:
        mark.add_background_rectangle(opacity=1, buff=0.05)

    return VGroup(axes, x_label, y_label, x_ticks, y_ticks)


def make_equation():
    # Equation in corner
    eq = MathTex(r"y=\sin x", color=GRAPH_COLOR).scale(0.9).to_corner(UR).shift(LEFT * 0.3 + DOWN * 0.2)
    eq_box = SurroundingRectangle(eq, buff=0.18, corner_radius=0.08, color=GRAY, stroke_width=1.5)

    return VGroup(eq_box, eq)


def make_angle_arc(angle, radius=ANGLE_RADIUS, center=CIRCLE_CENTER):
    # Sizes of the arrow tip, a small angle has a smaller tip
    tip_angle = min(0.16 / radius, angle)
    tip_width = 0.14 * tip_angle / (0.16 / radius)

    # Arc from the horizontal line towards the radius
    arc = Arc(
        radius=radius,
        start_angle=0,
        angle=angle - tip_angle,
        arc_center=center,
        color=X_AXIS_COLOR,
        stroke_width=3,
    )

    # Arrow tip at the radius, it shows the orientation of the angle
    tip_end = circle_point(angle, radius, center)
    tip_start = circle_point(angle - tip_angle, radius, center)
    tip_side = rotate_vector(normalize(tip_end - tip_start), PI / 2) * tip_width / 2
    tip = Polygon(
        tip_end,
        tip_start + tip_side,
        tip_start - tip_side,
        color=X_AXIS_COLOR,
        fill_opacity=1,
        stroke_width=0,
    )

    return VGroup(arc, tip)


def make_table_dots(axes, x):
    # Dot on the circle and dot on the graph for one table value
    return VGroup(
        Dot(circle_point(x), radius=DOT_RADIUS, color=POINT_COLOR),
        Dot(axes.c2p(x, np.sin(x)), radius=DOT_RADIUS, color=POINT_COLOR),
    )


def make_table():
    # Sizes of the cells
    header_width = 0.9
    cell_width = 0.72
    row_height = 0.7
    width = header_width + cell_width * len(TABLE_VALUES)

    # Border and lines between the cells
    border = Rectangle(width=width, height=2 * row_height, color=GRAY, stroke_width=1.5)
    border.move_to(TABLE_CORNER, aligned_edge=UL)
    row_line = Line(
        TABLE_CORNER + DOWN * row_height,
        TABLE_CORNER + DOWN * row_height + RIGHT * width,
        color=GRAY,
        stroke_width=1.5,
    )
    column_lines = VGroup(*[
        Line(
            TABLE_CORNER + RIGHT * (header_width + i * cell_width),
            TABLE_CORNER + RIGHT * (header_width + i * cell_width) + DOWN * 2 * row_height,
            color=GRAY,
            stroke_width=1.5,
        )
        for i in range(len(TABLE_VALUES))
    ])

    # Names of the rows
    x_name = MathTex("x", color=X_AXIS_COLOR).scale(0.6)
    x_name.move_to(TABLE_CORNER + RIGHT * 0.5 * header_width + DOWN * 0.5 * row_height)
    sine_name = MathTex(r"\sin x", color=Y_AXIS_COLOR).scale(0.6)
    sine_name.move_to(TABLE_CORNER + RIGHT * 0.5 * header_width + DOWN * 1.5 * row_height)

    # Values of x and of sin x, one column for each table value
    x_cells = VGroup()
    sine_cells = VGroup()
    for i, (_, x_tex, sine_tex) in enumerate(TABLE_VALUES):
        column = TABLE_CORNER + RIGHT * (header_width + (i + 0.5) * cell_width)
        x_cells.add(MathTex(x_tex, color=X_AXIS_COLOR).scale(0.48).move_to(column + DOWN * 0.5 * row_height))
        sine_cells.add(MathTex(sine_tex, color=Y_AXIS_COLOR).scale(0.48).move_to(column + DOWN * 1.5 * row_height))

    grid = VGroup(border, row_line, column_lines, x_name, sine_name)

    return VGroup(grid, x_cells, sine_cells)


class UnitCircleIntro(Scene):
    def construct(self):
        # Unit circle in the middle of the scene
        circle, h_line, v_line = make_unit_circle(BIG_RADIUS, ORIGIN)

        title = Text("Jednotková kružnice", font_size=36).to_edge(UP)

        # Radius of the circle
        radius_line = Line(ORIGIN, circle.point_at_angle(PI / 4), color=YELLOW, stroke_width=5)
        center_dot = Dot(ORIGIN, radius=DOT_RADIUS, color=YELLOW)
        radius_label = MathTex("r = 1", color=YELLOW).scale(0.9).next_to(radius_line.get_center(), UL, buff=0.1)
        radius_text = Text("poloměr", font_size=24, color=YELLOW).next_to(radius_label, UP, buff=0.15)

        # Circumference of the circle
        circumference = circle.copy().set_stroke(color=GREEN_A, width=10)
        circumference_label = MathTex(r"o = 2\pi r = 2\pi", color=CIRCLE_COLOR).scale(0.9).next_to(circle, RIGHT, buff=0.6)
        circumference_text = Text("obvod", font_size=24, color=CIRCLE_COLOR).next_to(circumference_label, UP, buff=0.15)

        # Angle x between the horizontal direction and the radius
        angle = ValueTracker(0.01)
        angle_guide = DashedLine(ORIGIN, RIGHT * BIG_RADIUS, dash_length=0.08, color=GRAY, stroke_width=2)
        angle_arc = always_redraw(lambda: make_angle_arc(angle.get_value(), 0.9, ORIGIN))
        angle_name = MathTex("x", color=CIRCLE_COLOR).scale(0.9).move_to(circle_point(PI / 8, 1.3, ORIGIN))
        angle_text = Paragraph("Úhel je měřen", "v radiánech", alignment="center", font_size=24, color=CIRCLE_COLOR).next_to(circumference_label, DOWN, buff=0.5)
        angle_label = MathTex(r"x = 45^{\circ} = \frac{\pi}{4}", color=CIRCLE_COLOR).scale(0.9).next_to(angle_text, DOWN, buff=0.15)

        # Write the title and draw the circle
        self.play(Write(title))
        self.play(Create(circle), run_time=2)

        # Draw the radius and show its length
        self.play(FadeIn(center_dot), Create(radius_line))
        self.play(Write(radius_label), FadeIn(radius_text))
        self.wait(1)

        # Go once around the circle and show its circumference
        self.play(Create(circumference), run_time=3)
        self.play(Write(circumference_label), FadeIn(circumference_text))
        self.wait(1.5)

        # Draw the arc of the angle x up to the radius and show that it is measured in radians
        self.play(Create(angle_guide))
        self.add(angle_arc)
        self.play(angle.animate.set_value(PI / 4), FadeIn(angle_name), run_time=1.5)
        self.play(Write(angle_label), FadeIn(angle_text))
        self.wait(2)

        # Hide the radius, the circumference and the angle
        self.play(
            FadeOut(center_dot), FadeOut(radius_line), FadeOut(radius_label), FadeOut(radius_text),
            FadeOut(circumference), FadeOut(circumference_label), FadeOut(circumference_text),
            FadeOut(angle_guide), FadeOut(angle_arc), FadeOut(angle_name), FadeOut(angle_text), FadeOut(angle_label),
        )

        # Draw the horizontal and the vertical line into the circle
        self.play(Create(h_line))
        self.play(Create(v_line))
        self.wait(1)

        # Hide the title, only the circle stays for the next scene
        self.play(FadeOut(title))
        self.wait(0.5)


class CircleNextToAxes(Scene):
    def construct(self):
        # Unit circle as the previous scene left it
        unit_circle = make_unit_circle(BIG_RADIUS, ORIGIN)

        axes, x_label, y_label, x_ticks, y_ticks = make_sine_axes()

        self.add(unit_circle)
        self.wait(0.5)

        # Shrink the circle and move it to the left
        self.play(unit_circle.animate.scale(SMALL_RADIUS / BIG_RADIUS).move_to(CIRCLE_CENTER), run_time=2)

        # Draw the y axis and then the x axis
        self.play(Create(axes.y_axis), FadeIn(y_label), FadeIn(y_ticks))
        self.play(Create(axes.x_axis), FadeIn(x_label), FadeIn(x_ticks), run_time=2)
        self.wait(0.5)


class SineFromUnitCircle(Scene):
    def construct(self):
        # Circle and axes as the previous scene left them
        unit_circle = make_unit_circle()
        axes, x_label, y_label, x_ticks, y_ticks = make_sine_axes()

        # Table of the table values, it is filled during the turn
        grid, x_cells, sine_cells = make_table()

        # Equation under the graph
        equation = make_equation().next_to(axes, DOWN, buff=0.5)

        # Angle of the radius, it is also x on the graph
        angle = ValueTracker(0)

        # Radius (hypotenuse) that goes around the circle
        radius_line = always_redraw(
            lambda: Line(
                CIRCLE_CENTER,
                circle_point(angle.get_value()),
                color=POINT_COLOR,
                stroke_width=4,
            )
        )

        # Value of sine on the vertical line of the circle
        sine_line = always_redraw(
            lambda: Line(
                CIRCLE_CENTER,
                CIRCLE_CENTER + UP * SMALL_RADIUS * np.sin(angle.get_value()),
                color=VERTICAL_COLOR,
                stroke_width=10,
            )
        )
        sine_dot = always_redraw(
            lambda: Dot(
                CIRCLE_CENTER + UP * SMALL_RADIUS * np.sin(angle.get_value()),
                radius=DOT_RADIUS,
                color=VERTICAL_COLOR,
            )
        )

        # Dashed line in the height of sine, from the circle to the graph
        level_line = always_redraw(
            lambda: DashedLine(
                CIRCLE_CENTER
                + RIGHT * SMALL_RADIUS * min(np.cos(angle.get_value()), 0)
                + UP * SMALL_RADIUS * np.sin(angle.get_value()),
                axes.c2p(angle.get_value(), np.sin(angle.get_value())),
                dash_length=0.08,
                color=GRAY,
                stroke_width=2,
            )
        )

        # Sine function drawn up to the current angle
        graph = always_redraw(
            lambda: axes.plot(
                np.sin,
                x_range=[0, max(angle.get_value(), 0.01), 0.05],
                color=GRAPH_COLOR,
                stroke_width=4,
            )
        )

        # End of the radius and end of the graph
        circle_dot = always_redraw(
            lambda: Dot(circle_point(angle.get_value()), radius=DOT_RADIUS, color=GRAPH_COLOR)
        )
        graph_dot = always_redraw(
            lambda: Dot(
                axes.c2p(angle.get_value(), np.sin(angle.get_value())),
                radius=DOT_RADIUS,
                color=GRAPH_COLOR,
            )
        )

        # Oriented angle x between the horizontal line and the radius
        angle_arc = always_redraw(lambda: make_angle_arc(max(angle.get_value(), 0.01)))

        # Name of the angle, it stays next to the arc and is hidden while the angle is too small
        angle_label = MathTex("x", color=X_AXIS_COLOR).scale(0.7)
        angle_label.add_updater(
            lambda m: m.move_to(
                circle_point(min(angle.get_value() / 2, PI / 4), ANGLE_RADIUS + 0.27)
            ).set_opacity(min(angle.get_value() / 0.5, 1))
        )

        # Value of sine as a number under the circle
        sine_text = MathTex(r"\sin x =", color=VERTICAL_COLOR, font_size=42)
        sine_number = DecimalNumber(0, num_decimal_places=2, color=VERTICAL_COLOR, font_size=42)
        sine_value = VGroup(sine_text, sine_number).arrange(RIGHT, buff=0.15, aligned_edge=DOWN)
        sine_value.next_to(unit_circle, DOWN, buff=0.5)
        sine_number.add_updater(lambda m: m.set_value(np.sin(angle.get_value())))

        self.add(unit_circle, axes, x_label, y_label, x_ticks, y_ticks)
        self.wait(0.5)

        # Show the empty table and the equation
        self.play(FadeIn(grid), FadeIn(equation))

        # Draw the radius and show the value of sine, the dashed line stays behind everything else
        self.play(Create(radius_line), FadeIn(circle_dot))
        self.bring_to_back(level_line)
        self.play(FadeIn(level_line), FadeIn(sine_dot), FadeIn(graph_dot), FadeIn(sine_value))
        self.add(sine_line, graph, angle_arc, angle_label)
        self.bring_to_front(sine_dot, circle_dot, graph_dot)
        self.wait(0.5)

        previous = 0
        for i, (multiple, _, _) in enumerate(TABLE_VALUES):
            # Turn the radius to the next table value, the first one is x = 0 where it already is
            if multiple > previous:
                self.play(
                    angle.animate.set_value(multiple * np.pi),
                    run_time=TURN_TIME * (multiple - previous) / 2,
                )
                previous = multiple

            # Stop there, leave the dots and write the values into the table
            table_circle_dot, table_graph_dot = make_table_dots(axes, multiple * np.pi)
            self.play(
                FadeIn(table_circle_dot, scale=3),
                FadeIn(table_graph_dot, scale=3),
                Write(x_cells[i]),
                Write(sine_cells[i]),
                run_time=0.8,
            )
            self.wait(0.6)

        self.wait(2)
