"""
s4a_operation_steps.py — 第四幕第1段(~8s)
实验步骤概览
- 3张文字卡片依次淡入
- 简单退磁动画作为视觉点缀
"""
import os
import numpy as np
from manim import *
from manim import config as manim_config

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import (
    CN_FONT, BG_COLOR, PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE,
    TEXT_PRIMARY, TEXT_SECONDARY, TITLE_COLOR, COLOR_ACCENT,
    AXIS_COLOR, T_TRANSITION,
)
from utils import setup_scene

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE


class S4aOperationSteps(Scene):
    def construct(self):
        setup_scene(self)
        self.show_steps()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_steps(self):
        # ── 标题 ──
        title = Text("实验步骤", font_size=32, color=TITLE_COLOR,
                     font=CN_FONT, disable_ligatures=True)
        title.to_edge(UP, buff=0.4)
        self.play(FadeIn(title), run_time=0.5)

        # ── 三张卡片 ──
        card1 = self._make_card(
            "① 按原理图接线, Ux→CH1(AC), Uy→CH2(DC), 示波器XY模式"
        )
        card2 = self._make_card(
            "② 退磁: 幅度从大调到零"
        )
        card3 = self._make_card(
            "③ 增大幅度至饱和, 读取Bs, Br, Hc"
        )

        cards = VGroup(card1, card2, card3)
        cards.arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        cards.move_to(ORIGIN)

        # 依次显示
        self.play(FadeIn(card1, shift=DOWN * 0.2), run_time=0.8)
        self.wait(0.5)
        self.play(FadeIn(card2, shift=DOWN * 0.2), run_time=0.8)
        self.wait(0.5)
        self.play(FadeIn(card3, shift=DOWN * 0.2), run_time=0.8)

        # ── 退磁动画点缀(小螺旋收敛) ──
        spiral = self._make_demagnetization_spiral()
        spiral.scale(0.6).to_corner(DR, buff=0.8)

        self.play(Create(spiral), run_time=2.0, rate_func=linear)

        self.wait(1.0)

    def _make_card(self, text):
        """创建一张步骤卡片"""
        txt = Text(text, font_size=24, color=TEXT_PRIMARY,
                   font=CN_FONT, disable_ligatures=True,
                   line_spacing=1.2)
        # 文字左对齐
        txt.align_to(ORIGIN, LEFT)
        return txt

    def _make_demagnetization_spiral(self):
        """退磁螺旋: 振幅逐渐减小的回线"""
        n_loops = 4
        pts_per_loop = 50
        points = []

        for loop in range(n_loops):
            # 振幅衰减
            amp = 1.0 - loop / n_loops
            for i in range(pts_per_loop):
                theta = i / pts_per_loop * 2 * np.pi
                # 简单椭圆回线
                if i < pts_per_loop // 2:
                    # 上半
                    x = amp * np.sin(theta)
                    y = amp * np.cos(theta) * 0.6
                else:
                    # 下半
                    x = amp * np.sin(theta)
                    y = amp * np.cos(theta) * 0.6 * 0.8

                points.append([x, y, 0])

        spiral = VMobject(color=COLOR_ACCENT, stroke_width=2)
        spiral.set_points_as_corners(points)
        return spiral
