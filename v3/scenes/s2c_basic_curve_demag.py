"""
s2c_basic_curve_demag.py — 第二幕第3段(~10s)
基本磁化曲线(前5s) + 退磁螺旋(后5s)
- 前半: 5条不同幅度回线, 顶点连线=基本磁化曲线, 对比起始磁化曲线
- 后半: 退磁螺旋缩短版
"""
import os
import numpy as np
from manim import *
from manim import config as manim_config

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import (
    CN_FONT, BG_COLOR, PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE,
    TEXT_PRIMARY, TEXT_SECONDARY,
    COLOR_H, COLOR_B, COLOR_ACCENT, AXIS_COLOR, CURVE_BLUE,
    HC, H_MAX, BS, A_TANH, BR,
    T_TRANSITION,
)
from utils import setup_scene

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE

DECAY = 0.68
N_LOOPS = 6
N_PTS = 120


def _loop_at_amplitude(amp_frac, n_pts=80):
    """生成指定幅度的磁滞回线"""
    h_max = H_MAX * amp_frac
    hc_eff = HC * min(amp_frac * 1.1, 1.0)
    bs_eff = BS * float(np.tanh(h_max / (A_TANH * 0.6)))
    a_eff = max(hc_eff / np.arctanh(min(0.99, 0.65 * amp_frac + 0.3)), 0.5)
    H_arr = np.linspace(-h_max, h_max, n_pts)
    B_upper = bs_eff * np.tanh((H_arr + hc_eff) / a_eff)
    B_lower = bs_eff * np.tanh((H_arr - hc_eff) / a_eff)
    return H_arr, B_upper, B_lower


def _build_spiral():
    """退磁螺旋"""
    all_H, all_B = [], []
    for i in range(N_LOOPS):
        scale = DECAY ** i
        h_max = H_MAX * scale
        bs = BS * scale
        hc = HC * scale
        a = A_TANH * scale
        H_up = np.linspace(h_max, -h_max, N_PTS)
        B_up = bs * np.tanh((H_up + hc) / a)
        all_H.extend(H_up.tolist())
        all_B.extend(B_up.tolist())
        h_next = H_MAX * (DECAY ** (i + 1)) if i < N_LOOPS - 1 else 0.0
        H_dn = np.linspace(-h_max, h_next, N_PTS)
        B_dn = bs * np.tanh((H_dn - hc) / a)
        all_H.extend(H_dn.tolist())
        all_B.extend(B_dn.tolist())
    return np.array(all_H), np.array(all_B)


def _coil_icon():
    ring = Annulus(inner_radius=0.25, outer_radius=0.4,
                  color=AXIS_COLOR, fill_color="#CBD5E0",
                  fill_opacity=0.6, stroke_width=1.5)
    icon = VGroup(ring)
    icon.scale(0.7).to_corner(UL, buff=0.4)
    return icon


class S2cBasicCurveDemag(Scene):
    def construct(self):
        setup_scene(self)
        self.add(_coil_icon())
        self.show_basic_curve()
        self.show_demag()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_basic_curve(self):
        """前半: 基本磁化曲线"""
        axes = Axes(
            x_range=[-H_MAX * 1.1, H_MAX * 1.1, H_MAX / 4],
            y_range=[-BS * 1.2, BS * 1.2, 0.3],
            x_length=7.0, y_length=4.5,
            axis_config={"color": AXIS_COLOR, "stroke_width": 2,
                         "include_tip": True, "tip_length": 0.12},
            x_axis_config={"include_numbers": False},
            y_axis_config={"include_numbers": False},
        )
        axes.move_to(DOWN * 0.3)
        h_lbl = MathTex("H", font_size=22, color=AXIS_COLOR)
        h_lbl.next_to(axes.x_axis.get_right(), DOWN, buff=0.1)
        b_lbl = MathTex("B", font_size=22, color=AXIS_COLOR)
        b_lbl.next_to(axes.y_axis.get_top(), LEFT, buff=0.1)
        self.play(Create(axes), Write(h_lbl), Write(b_lbl), run_time=0.5)
        self.axes = axes

        # 画多条回线
        amp_fracs = [0.2, 0.4, 0.6, 0.8, 1.0]
        loop_color = "#A0AEC0"
        top_dots = []

        for amp in amp_fracs:
            H_arr, B_up, B_low = _loop_at_amplitude(amp)
            up_pts = [axes.c2p(H_arr[j], B_up[j]) for j in range(len(H_arr))]
            low_pts = [axes.c2p(H_arr[j], B_low[j])
                       for j in range(len(H_arr) - 1, -1, -1)]
            loop_pts = up_pts + low_pts + [up_pts[0]]
            loop_vmob = VMobject(color=loop_color, stroke_width=1.5,
                                 stroke_opacity=0.5)
            loop_vmob.set_points_as_corners(loop_pts)
            td = Dot(axes.c2p(H_arr[-1], B_up[-1]), color=COLOR_H, radius=0.07)
            top_dots.append(td)
            self.play(Create(loop_vmob), FadeIn(td), run_time=0.4)

        # 顶点连线
        top_positions = [axes.c2p(0, 0)] + [d.get_center() for d in top_dots]
        basic_line = VMobject(color=COLOR_H, stroke_width=3)
        basic_line.set_points_as_corners(top_positions)
        basic_curve = DashedVMobject(basic_line, num_dashes=20)
        basic_label = Text("基本磁化曲线", font_size=18, color=COLOR_H,
                           font=CN_FONT, disable_ligatures=True)
        basic_label.to_corner(UR, buff=0.8).shift(DOWN * 0.5)

        self.play(Create(basic_curve), Write(basic_label), run_time=0.8)

        # 对比起始磁化曲线
        def b_initial(h):
            return BS * float(np.tanh(h / (A_TANH * 0.6)))
        H_init = np.linspace(0, H_MAX, 80)
        init_pts = [axes.c2p(h, b_initial(h)) for h in H_init]
        init_curve = VMobject(color=COLOR_B, stroke_width=2.0, stroke_opacity=0.4)
        init_curve.set_points_as_corners(init_pts)
        init_lbl = Text("(起始磁化曲线)", font_size=14, color=COLOR_B,
                        font=CN_FONT, disable_ligatures=True)
        init_lbl.next_to(basic_label, DOWN, buff=0.12)

        # 画面文字
        diff_note = Text("基本磁化曲线可重复 ≠ 起始(一次性)", font_size=14,
                         color=TEXT_SECONDARY, font=CN_FONT,
                         disable_ligatures=True)
        diff_note.next_to(init_lbl, DOWN, buff=0.12)

        self.play(Create(init_curve), FadeIn(init_lbl),
                  FadeIn(diff_note), run_time=0.5)
        self.wait(0.8)

        # 清除准备退磁
        self.play(FadeOut(*[m for m in self.mobjects
                            if m not in [self.mobjects[0], self.mobjects[1]]]),
                  run_time=0.3)

    def show_demag(self):
        """后半: 退磁螺旋"""
        axes = Axes(
            x_range=[-H_MAX, H_MAX, H_MAX / 2],
            y_range=[-BS * 1.2, BS * 1.2, 0.5],
            x_length=7.0, y_length=4.5,
            axis_config={"color": AXIS_COLOR, "stroke_width": 2,
                         "include_tip": True, "tip_length": 0.12},
            x_axis_config={"include_numbers": False},
            y_axis_config={"include_numbers": False},
        )
        axes.move_to(DOWN * 0.3)
        self.play(Create(axes), run_time=0.3)

        H_arr, B_arr = _build_spiral()
        spiral_pts = [axes.c2p(float(H_arr[j]), float(B_arr[j]))
                      for j in range(len(H_arr))]
        spiral_curve = VMobject(color=CURVE_BLUE, stroke_width=2.5)
        spiral_curve.set_points_as_corners(spiral_pts)

        self.play(Create(spiral_curve), run_time=2.5, rate_func=linear)

        # 标注原点
        o_dot = Dot(axes.c2p(0, 0), color=COLOR_ACCENT, radius=0.1)
        o_label = Text("退磁完成", font_size=16, color=COLOR_ACCENT,
                       font=CN_FONT, disable_ligatures=True)
        o_label.next_to(o_dot, DR, buff=0.12)
        self.play(FadeIn(o_dot), Write(o_label), run_time=0.4)
        self.wait(0.8)
