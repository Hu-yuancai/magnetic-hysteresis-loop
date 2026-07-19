"""
s4b_amplitude_effect.py — 第四幕第2段(~10s)
幅度效应: 多个回线在不同幅度下的形状变化
- 从窄梭形(低幅度)到饱和平顶(高幅度)
- 顶点连线 = 基本磁化曲线
- 画面文字说明(不念)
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
    COLOR_H, COLOR_B, COLOR_ACCENT, AXIS_COLOR, CURVE_BLUE,
    BS, BR, HC, A_TANH, H_MAX, T_TRANSITION,
)
from utils import setup_scene, make_bh_axes

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE


class S4bAmplitudeEffect(Scene):
    def construct(self):
        setup_scene(self)
        self.show_amplitude_loops()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_amplitude_loops(self):
        # ── 标题 ──
        title = Text("幅度对回线形状的影响", font_size=28, color=TITLE_COLOR,
                     font=CN_FONT, disable_ligatures=True)
        title.to_edge(UP, buff=0.4)
        self.play(FadeIn(title), run_time=0.5)

        # ── B-H坐标轴 ──
        axes_group = make_bh_axes(width=7.0, height=5.0)
        axes_group.move_to(LEFT * 1.0 + DOWN * 0.2)
        self.play(Create(axes_group), run_time=0.8)
        axes = axes_group[0]

        # ── 不同幅度的回线(20%, 40%, 60%, 80%, 100%) ──
        amplitudes = [0.2, 0.4, 0.6, 0.8, 1.0]
        colors = ["#A0AEC0", "#718096", "#4A5568", COLOR_B, CURVE_BLUE]
        loops = VGroup()
        top_points = []

        for i, amp in enumerate(amplitudes):
            h_max_i = H_MAX * amp
            hc_i = HC * amp
            a_i = hc_i / np.arctanh(BR / BS) if amp > 0.15 else A_TANH * 0.5

            # 上支
            h_upper = np.linspace(h_max_i, -h_max_i, 100)
            b_upper = BS * np.tanh((h_upper + hc_i) / a_i)

            # 下支
            h_lower = np.linspace(-h_max_i, h_max_i, 100)
            b_lower = BS * np.tanh((h_lower - hc_i) / a_i)

            # 绘制
            upper_pts = [axes.c2p(h, b) for h, b in zip(h_upper, b_upper)]
            lower_pts = [axes.c2p(h, b) for h, b in zip(h_lower, b_lower)]

            loop = VMobject(color=colors[i], stroke_width=2 if i < 4 else 3)
            loop.set_points_as_corners(upper_pts + lower_pts)
            loops.add(loop)

            # 记录顶点(h_max_i, b_upper[0])
            top_points.append(axes.c2p(h_max_i, b_upper[0]))

        # 逐个显示回线
        self.play(
            LaggedStart(*[Create(loop) for loop in loops],
                        lag_ratio=0.15),
            run_time=4.0,
        )

        # ── 连接顶点 = 基本磁化曲线 ──
        basic_curve = VMobject(color=COLOR_ACCENT, stroke_width=2.5,
                               stroke_opacity=0.8)
        # 添加原点
        basic_pts = [axes.c2p(0, 0)] + top_points
        basic_curve.set_points_as_corners(basic_pts)
        basic_curve_dashed = DashedVMobject(basic_curve, num_dashes=30)

        basic_label = Text("基本磁化曲线", font_size=16, color=COLOR_ACCENT,
                          font=CN_FONT, disable_ligatures=True)
        basic_label.next_to(top_points[-1], UR, buff=0.2)
        arrow_to_curve = Arrow(basic_label.get_left(), top_points[-1],
                              color=COLOR_ACCENT, stroke_width=1.5,
                              buff=0.1, max_tip_length_to_length_ratio=0.15)

        self.play(
            Create(basic_curve_dashed),
            FadeIn(basic_label),
            Create(arrow_to_curve),
            run_time=1.2,
        )

        # ── 画面文字说明 ──
        notes = VGroup(
            Text("低幅度 = 线性(窄梭)", font_size=16, color=TEXT_SECONDARY,
                 font=CN_FONT, disable_ligatures=True),
            Text("高幅度 = 饱和(平顶)", font_size=16, color=TEXT_SECONDARY,
                 font=CN_FONT, disable_ligatures=True),
            Text("大幅度+高频 = 耦合展宽", font_size=16, color=COLOR_ACCENT,
                 font=CN_FONT, disable_ligatures=True),
        )
        notes.arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        notes.to_corner(DR, buff=0.5)

        self.play(FadeIn(notes, shift=UP * 0.1), run_time=0.6)

        self.wait(2.0)
