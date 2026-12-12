__manim__ = "render"

from manim import *
import numpy as np

from cos_fun import make_annotated_image


class CosineBase(Scene):
    shared_state = None

    def make_formula(self):
        formula = MathTex(
            r"f(x) = A \cos(kx + b) + D",
            substrings_to_isolate=["A", "k", "b", "D"]
        ).scale(1.0)

        formula.to_edge(UP)
        formula.set_color_by_tex("A", YELLOW)
        formula.set_color_by_tex("k", TEAL)
        formula.set_color_by_tex("b", RED)
        formula.set_color_by_tex("D", GREEN)

        formula.get_part_by_tex("A").scale(self.A_scale.get_value())
        formula.get_part_by_tex("k").scale(self.k_scale.get_value())
        formula.get_part_by_tex("b").scale(self.b_scale.get_value())
        formula.get_part_by_tex("D").scale(self.D_scale.get_value())
        
        return formula
    
    def setup_scene(self, explanation=True):
        self.A_val = ValueTracker(1.0)
        self.k_val = ValueTracker(1.0)
        self.b_val = ValueTracker(0.0)
        self.D_val = ValueTracker(0.0)
        self.A_scale = ValueTracker(1.0)
        self.k_scale = ValueTracker(1.0)
        self.b_scale = ValueTracker(1.0)
        self.D_scale = ValueTracker(1.0)
        
        self.axes = Axes(
            x_range=[-2 * np.pi, 2 * np.pi, np.pi / 2],
            y_range=[-4, 4, 1],
            x_length=10,
            y_length=5,
            axis_config={"include_numbers": False},
            tips=False,
        ).to_edge(DOWN)

        self.x_label = MathTex("x").scale(0.8).next_to(self.axes.x_axis, RIGHT)
        self.y_label = MathTex("y").scale(0.8).next_to(self.axes.y_axis, UP)

        self.x_ticks = VGroup(
            MathTex("-2\\pi").scale(0.6).next_to(self.axes.c2p(-2 * np.pi, 0), DOWN, buff=0.2),
            MathTex("-\\pi").scale(0.6).next_to(self.axes.c2p(-np.pi, 0), DOWN, buff=0.2),
            MathTex("0").scale(0.6).next_to(self.axes.c2p(0.15, 0), DOWN, buff=0.2),
            MathTex("\\pi").scale(0.6).next_to(self.axes.c2p(np.pi, 0), DOWN, buff=0.2),
            MathTex("2\\pi").scale(0.6).next_to(self.axes.c2p(2 * np.pi, 0), DOWN, buff=0.2),
        )

        self.formula = always_redraw(lambda: self.make_formula())

        if explanation:
            self.explanation = Text(
                "Obecná kosinová funkce",
                font_size=30
            ).next_to(self.formula, DOWN, buff=0.3)
        else:
            self.explanation = None

        self.values_text = always_redraw(
            lambda: VGroup(
                MathTex(f"A = {self.A_val.get_value():.2f}", color=YELLOW).scale(self.A_scale.get_value()),
                MathTex(f"k = {self.k_val.get_value():.2f}", color=TEAL).scale(self.k_scale.get_value()),
                MathTex(f"b = {self.b_val.get_value():.2f}", color=RED).scale(self.b_scale.get_value()),
                MathTex(f"D = {self.D_val.get_value():.2f}", color=GREEN).scale(self.D_scale.get_value()),
            )
            .arrange(DOWN, aligned_edge=LEFT, buff=0.18)
            .scale(0.8)
            .to_corner(UL)
            .shift(DOWN * 0.7)
        )

        self.midline = always_redraw(
            lambda: DashedVMobject(
                self.axes.plot(
                    lambda x: self.D_val.get_value(),
                    x_range=[-2 * np.pi, 2 * np.pi],
                    color=GRAY,
                )
            )
        )

        self.graph = always_redraw(
            lambda: self.axes.plot(
                lambda x: self.A_val.get_value() * np.cos(
                    self.k_val.get_value() * x + self.b_val.get_value()
                ) + self.D_val.get_value(),
                x_range=[-2 * np.pi, 2 * np.pi],
                color=BLUE,
            )
        )

        self.amplitude_line = always_redraw(
            lambda: Line(
                self.axes.c2p(0, self.D_val.get_value()),
                self.axes.c2p(0, self.D_val.get_value() + self.A_val.get_value()),
                color=YELLOW,
                stroke_width=6,
            )
        )

        self.amplitude_label = always_redraw(
            lambda: MathTex("A", color=YELLOW).scale(0.8).next_to(
                self.amplitude_line, RIGHT, buff=0.1
            )
        )
        
        self.offset_line = always_redraw(
            lambda: Line(
                self.axes.c2p(0, 0),
                self.axes.c2p(0, self.D_val.get_value()),
                color = GREEN,
                stroke_width = 6,
                
            )
        )
        
        self.offset_label = always_redraw(
            lambda: MathTex("D", color=GREEN).scale(0.8).next_to(
                self.offset_line, LEFT, buff=0.1
            )
        )
        
        self.period_line = always_redraw(
            lambda: Line(
                self.axes.c2p(- self.b_val.get_value() / self.k_val.get_value(), 0),
                self.axes.c2p((2 * np.pi - self.b_val.get_value()) / self.k_val.get_value(), 0),
                color = TEAL,
                stroke_width = 6,
            )
        )
        
        self.period_label = always_redraw(
            lambda: MathTex("T", color=TEAL).scale(0.8).next_to(
                self.period_line, UP, buff=0.1
            )
        )

        self.b_shift = always_redraw(
            lambda: Line(
                self.axes.c2p(0, 0),
                self.axes.c2p(- self.b_val.get_value() / self.k_val.get_value(), 0),
                color = RED,
                stroke_width = 6,
            )
        )
        
        self.b_label = always_redraw(
            lambda: MathTex("-b/k", color=RED).scale(0.8).next_to(
                self.b_shift, UP, buff=0.1
            )
        )
        
        self.base_objects = [
            self.formula,
            self.axes,
            self.x_label,
            self.y_label,
            self.x_ticks,
            self.values_text,
            self.midline,
            self.graph,
        ]

        if self.explanation is not None:
            self.base_objects.insert(1, self.explanation)

    def make_info_panel(self, title, color, lines):
        title_text = Text(title, font_size=28, color=color, weight=BOLD)
        body = VGroup(*[Text(line, font_size=22) for line in lines]).arrange(
            DOWN, aligned_edge=LEFT, buff=0.15
        )
        panel = VGroup(title_text, body).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        box = SurroundingRectangle(panel, buff=0.25, corner_radius=0.12, color=color)
        return VGroup(box, panel).to_corner(UR).shift(LEFT * 0.4 + DOWN * 0.9)

    def add_base(self):
        self.add(*self.base_objects)

    def capture_state(self):
        return {
            "A": self.A_val.get_value(),
            "k": self.k_val.get_value(),
            "b": self.b_val.get_value(),
            "D": self.D_val.get_value(),
            "formula_visible": self.formula in self.mobjects,
            "explanation_visible": (self.explanation in self.mobjects) if self.explanation is not None else False,
            "axes_visible": self.axes in self.mobjects,
            "x_label_visible": self.x_label in self.mobjects,
            "y_label_visible": self.y_label in self.mobjects,
            "x_ticks_visible": self.x_ticks in self.mobjects,
            "values_visible": self.values_text in self.mobjects,
            "midline_visible": self.midline in self.mobjects,
            "graph_visible": self.graph in self.mobjects,
        }

    def propagate_state(self, state):
        self.A_val.set_value(state["A"])
        self.k_val.set_value(state["k"])
        self.b_val.set_value(state["b"])
        self.D_val.set_value(state["D"])

        mapping = [
            ("formula_visible", self.formula),
            ("explanation_visible", self.explanation),
            ("axes_visible", self.axes),
            ("x_label_visible", self.x_label),
            ("y_label_visible", self.y_label),
            ("x_ticks_visible", self.x_ticks),
            ("values_visible", self.values_text),
            ("midline_visible", self.midline),
            ("graph_visible", self.graph),
        ]

        for key, mob in mapping:
            if mob is None:
                continue

            if state[key]:
                if mob not in self.mobjects:
                    self.add(mob)
            else:
                if mob in self.mobjects:
                    self.remove(mob)


class GeneralCosineOverview(CosineBase):
    def construct(self):
        self.setup_scene(explanation=True)

        self.play(Write(self.formula), FadeIn(self.explanation))
        self.play(Create(self.axes), FadeIn(self.x_label), FadeIn(self.y_label), FadeIn(self.x_ticks))
        self.play(FadeIn(self.values_text))
        self.play(Create(self.midline), Create(self.graph))
        self.wait(1)

        # schovej formuli na konci
        self.play(FadeOut(self.explanation))
        self.wait(0.5)

        # ulož stav pro další scénu
        CosineBase.shared_state = self.capture_state()


class AmplitudeEffect(CosineBase):
    def construct(self):
        self.setup_scene(explanation=False)
        self.add_base()

        # aplikuj stav z předchozí scény
        if CosineBase.shared_state is not None:
            self.propagate_state(CosineBase.shared_state)

        info_A = self.make_info_panel(
            "A — amplituda",
            YELLOW,
            [
                "určuje výšku vlny",
                "měří se od střední přímky",
                "větší A => vyšší vrcholy",
            ],
        )

        self.play(FadeIn(self.amplitude_line), FadeIn(self.amplitude_label), FadeIn(info_A))
        self.play(self.A_scale.animate.set_value(1.5), run_time=2)
        self.play(self.A_val.animate.set_value(0.0), run_time=2)
        self.play(self.A_val.animate.set_value(2.0), run_time=2)
        self.play(self.A_val.animate.set_value(1.0), run_time=2)
        self.play(self.A_scale.animate.set_value(1.0), run_time=2)
        self.play(FadeOut(self.amplitude_line), FadeOut(self.amplitude_label))
        self.wait(1)

class VerticalShiftEffect(AmplitudeEffect):
    def construct(self):
        self.setup_scene(explanation=False)
        self.add_base()

        info_D = always_redraw(
            lambda: self.make_info_panel(
                "D — svislý posun",
                GREEN,
                [
                    "posouvá celou funkci nahoru / dolů",
                    f"střední přímka: y = {self.D_val.get_value():.2f}",
                    "nemění periodu ani amplitudu",
                ],
            )
        )

        self.play(FadeIn(self.offset_line), FadeIn(self.offset_label), FadeIn(info_D))
        self.play(self.D_scale.animate.set_value(1.5), run_time=2)
        self.play(self.D_val.animate.set_value(-1.0), run_time=2)
        self.play(self.D_val.animate.set_value(1.0), run_time=2)
        self.play(self.D_val.animate.set_value(0.0), run_time=2)
        self.play(self.D_scale.animate.set_value(1.0), run_time=2)
        self.play(FadeOut(self.offset_line), FadeOut(self.offset_label))
        self.wait(1)

class PeriodEffect(VerticalShiftEffect):
    def construct(self):
        self.setup_scene(explanation=False)
        self.add_base()

        info_k = always_redraw(
            lambda: self.make_info_panel(
                "k — perioda",
                TEAL,
                [
                    "mění vodorovné roztažení",
                    f"T = 2π / k = {2*np.pi / self.k_val.get_value():.2f}",
                    "větší k => kratší perioda",
                ],
            )
        )

        self.play(FadeIn(self.period_label), FadeIn(self.period_line), FadeIn(info_k))
        self.play(self.k_scale.animate.set_value(1.5), run_time=2)
        self.play(self.k_val.animate.set_value(2.0), run_time=2)
        self.play(self.k_val.animate.set_value(3.0), run_time=2)
        self.play(self.k_val.animate.set_value(1.0), run_time=2)
        self.play(self.k_scale.animate.set_value(1.0), run_time=2)
        self.play(FadeOut(self.period_line), FadeOut(self.period_label))
        self.wait(1)


class PhaseShiftEffect(PeriodEffect):
    def construct(self):
        self.setup_scene(explanation=False)
        self.add_base()

        info_b = always_redraw(
            lambda: self.make_info_panel(
                "b — fázový posun",
                RED,
                [
                    "posouvá graf doleva / doprava",
                    f"posun = -b / k = {-self.b_val.get_value() / self.k_val.get_value():.2f}",
                    "není to přímo vodorovný posun",
                ],
            )
        )

        self.play(FadeIn(self.b_shift), FadeIn(self.b_label), FadeIn(info_b))
        self.play(self.b_scale.animate.set_value(1.5), run_time=2)
        self.play(self.b_val.animate.set_value(np.pi / 2), run_time=2)
        self.play(self.b_val.animate.set_value(-np.pi / 2), run_time=2)
        self.play(self.b_val.animate.set_value(0.0), run_time=2)
        self.play(self.b_scale.animate.set_value(1.0), run_time=2)
        self.play(FadeOut(self.b_shift), FadeOut(self.b_label))
        self.wait(1)


class CosineSummary(PhaseShiftEffect):
    def construct(self):
        self.setup_scene(explanation=False)
        self.add_base()

        # souhrnný obrázek z cos_fun.py
        image = make_annotated_image()

        self.play(FadeOut(*self.base_objects))
        self.play(FadeIn(image))
        self.wait(3)
