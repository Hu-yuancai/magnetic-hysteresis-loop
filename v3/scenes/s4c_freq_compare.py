"""
s4c_freq_compare.py — 第四幕第3段(~10s)
频率比较: 不同频率下回线的变化
- 叠加显示25/50/100/150 Hz的回线
- 画面文字: 面积∝f, Hc随f线性增, Br基本不变
"""
import os
import numpy as np
from manim import *
from manim import config as manim_config

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import (
    CN_FONT, BG_COLOR, PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE,
    TEXT_PRIMARY, TEXT_SECONDARY, TITLE_COLOR,
    COLOR_H, COLOR_B, COLOR_ACCENT, AXIS_COLOR,
    BS, BR, HC, H_MAX, T_TRANSITION,
)
from utils import setup_scene, make_bh_axes
from utils.physics_utils import frequency_loop_points

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE


class S4cFreqCompare(Scene):
    def construct(self):
        setup_scene(self)
        self.show_frequency_comparison()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_frequency_comparison(self):
        # ── 标题 ──
        title = Text("频率对回线的影响", font_size=36, color=TITLE_COLOR,
                     font=CN_FONT, disable_ligatures=True)
        title.to_edge(UP, buff=0.4)
        self.play(FadeIn(title), run_time=0.5)

        # ── B-H坐标轴(统一范围) ──
        axes = Axes(
            x_range=[-500, 500, 200],
            y_range=[-0.45, 0.45, 0.2],
            x_length=6.5, y_length=4.8,
            axis_config={"color": AXIS_COLOR, "stroke_width": 2,
                         "include_tip": True, "tip_length": 0.1},
            x_axis_config={"include_numbers": False},
            y_axis_config={"include_numbers": False},
        )
        axes.move_to(RIGHT * 1.0 + DOWN * 0.2)
        h_lbl = MathTex("H\\;(\\mathrm{A/m})", font_size=22, color=AXIS_COLOR)
        h_lbl.next_to(axes.x_axis.get_right(), DOWN, buff=0.1)
        b_lbl = MathTex("B\\;(\\mathrm{T})", font_size=22, color=AXIS_COLOR)
        b_lbl.next_to(axes.y_axis.get_top(), LEFT, buff=0.1)
        self.play(Create(axes), Write(h_lbl), Write(b_lbl), run_time=0.8)

        # ── 不同频率的回线(统一H范围=500) ──
        frequencies = [25, 50, 100, 150]
        colors = ["#68D391", COLOR_B, "#F6AD55", COLOR_ACCENT]

        loops = VGroup()
        legends = VGroup()

        for i, freq in enumerate(frequencies):
            H_arr, B_upper, B_lower = frequency_loop_points(freq, n_points=150,
                                                             h_range=500.0)

            upper_pts = [axes.c2p(h, b) for h, b in zip(H_arr, B_upper)]
            lower_pts = [axes.c2p(h, b) for h, b in zip(H_arr[::-1], B_lower[::-1])]
            all_pts = upper_pts + lower_pts
            all_pts.append(all_pts[0])

            loop = VMobject(color=colors[i], stroke_width=2.5)
            loop.set_points_as_corners(all_pts)
            loops.add(loop)

            legend_line = Line(LEFT * 0.3, RIGHT * 0.3, color=colors[i],
                              stroke_width=2.5)
            legend_text = Text(f"{freq} Hz", font_size=20, color=colors[i],
                              font=CN_FONT, disable_ligatures=True)
            legend_text.next_to(legend_line, RIGHT, buff=0.1)
            legend_item = VGroup(legend_line, legend_text)
            legends.add(legend_item)

        for i, loop in enumerate(loops):
            self.play(Create(loop), run_time=1.0)
            self.wait(0.2)

        legends.arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        legends.to_corner(UR, buff=0.5)
        self.play(FadeIn(legends, lag_ratio=0.1), run_time=0.8)

        # ── 实验数据(左上方) ──
        from utils.physics_utils import FREQ_DATA
        data_title = Text("实测数据", font_size=22, color=TITLE_COLOR,
                         font=CN_FONT, disable_ligatures=True)
        data_rows = VGroup(data_title)
        header = Text("f(Hz)  Hc(A/m)  Br(T)", font_size=18,
                     color=TEXT_SECONDARY, font=CN_FONT, disable_ligatures=True)
        data_rows.add(header)
        for freq in frequencies:
            d = FREQ_DATA[freq]
            row_text = f" {freq:>3}    {d['Hc']:>5.1f}    {d['Br']:.3f}"
            row = Text(row_text, font_size=18, color=TEXT_PRIMARY,
                      font=CN_FONT, disable_ligatures=True)
            data_rows.add(row)
        data_rows.arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        data_rows.move_to(LEFT * 5.0 + UP * 0.8)
        self.play(FadeIn(data_rows, shift=DOWN * 0.1), run_time=0.8)

        # ── 结论文字(左下) ──
        notes = VGroup(
            Text("频率↑: Hc增大", font_size=22, color=COLOR_ACCENT,
                 font=CN_FONT, disable_ligatures=True),
            Text("回线变宽, 损耗增大", font_size=22, color=TEXT_PRIMARY,
                 font=CN_FONT, disable_ligatures=True),
        )
        notes.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        notes.move_to(LEFT * 5.0 + DOWN * 2.0)

        self.play(FadeIn(notes, shift=UP * 0.1), run_time=0.6)

        self.wait(2.0)
