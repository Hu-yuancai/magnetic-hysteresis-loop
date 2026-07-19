"""
s2d_soft_hard.py — 第二幕第4段(~8s)
软磁 vs 硬磁材料对比: 左右分屏
"""
import os
import numpy as np
from manim import *
from manim import config as manim_config

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import (
    CN_FONT, BG_COLOR, PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE,
    TEXT_PRIMARY, TEXT_SECONDARY, COLOR_SOFT, COLOR_ACCENT,
    AXIS_COLOR, HC, H_MAX,
    T_TRANSITION,
)
from utils import setup_scene

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE


class S2dSoftHard(Scene):
    def construct(self):
        setup_scene(self)
        self.compare()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def compare(self):
        # 左侧: 软磁
        axes_soft = Axes(
            x_range=[-500, 500, 250], y_range=[-1.3, 1.3, 0.5],
            x_length=4.2, y_length=3.5,
            axis_config={"color": AXIS_COLOR, "stroke_width": 1.5,
                         "include_tip": True, "tip_length": 0.06},
            x_axis_config={"include_numbers": False},
            y_axis_config={"include_numbers": False},
        )
        axes_soft.move_to(LEFT * 3.8 + UP * 0.3)

        # 轴标签
        h_lbl_soft = MathTex("H", font_size=18, color=AXIS_COLOR)
        h_lbl_soft.next_to(axes_soft.x_axis.get_right(), DOWN, buff=0.06)
        b_lbl_soft = MathTex("B", font_size=18, color=AXIS_COLOR)
        b_lbl_soft.next_to(axes_soft.y_axis.get_top(), LEFT, buff=0.06)

        soft_title = Text("软磁材料", font_size=30, color=COLOR_SOFT,
                          font=CN_FONT, disable_ligatures=True)
        soft_title.next_to(axes_soft, UP, buff=0.15)

        H_arr = np.linspace(-H_MAX, H_MAX, 140)
        hc_soft = HC * 0.6
        a_soft = max(hc_soft / 1.247, 1.0)

        b_soft_up = [float(np.tanh((h + hc_soft) / a_soft)) for h in H_arr]
        b_soft_lo = [float(np.tanh((h - hc_soft) / a_soft)) for h in H_arr]
        pts_soft = (
            [axes_soft.c2p(h, b) for h, b in zip(H_arr, b_soft_up)]
            + [axes_soft.c2p(h, b) for h, b in zip(H_arr[::-1], b_soft_lo[::-1])]
        )
        pts_soft.append(pts_soft[0])

        soft_upper = VMobject(color=COLOR_SOFT, stroke_width=3.0)
        soft_upper.set_points_as_corners(pts_soft)

        soft_app = Text("Hc小, 磁畴壁易移动", font_size=24,
                        color=TEXT_SECONDARY, font=CN_FONT,
                        disable_ligatures=True)
        soft_app.next_to(axes_soft, DOWN, buff=0.2)
        soft_use = Text("应用: 变压器铁芯", font_size=22,
                       color=TEXT_SECONDARY, font=CN_FONT,
                       disable_ligatures=True)
        soft_use.next_to(soft_app, DOWN, buff=0.08)

        # 右侧: 硬磁
        axes_hard = Axes(
            x_range=[-500, 500, 250], y_range=[-1.3, 1.3, 0.5],
            x_length=4.2, y_length=3.5,
            axis_config={"color": AXIS_COLOR, "stroke_width": 1.5,
                         "include_tip": True, "tip_length": 0.06},
            x_axis_config={"include_numbers": False},
            y_axis_config={"include_numbers": False},
        )
        axes_hard.move_to(RIGHT * 3.0 + UP * 0.3)

        # 轴标签
        h_lbl_hard = MathTex("H", font_size=18, color=AXIS_COLOR)
        h_lbl_hard.next_to(axes_hard.x_axis.get_right(), DOWN, buff=0.06)
        b_lbl_hard = MathTex("B", font_size=18, color=AXIS_COLOR)
        b_lbl_hard.next_to(axes_hard.y_axis.get_top(), LEFT, buff=0.06)

        hard_title = Text("硬磁材料", font_size=30, color=COLOR_ACCENT,
                          font=CN_FONT, disable_ligatures=True)
        hard_title.next_to(axes_hard, UP, buff=0.15)

        hc_hard = HC * 1.5
        a_hard = max(hc_hard / 1.247, 1.0)

        H_hard = np.linspace(-H_MAX, H_MAX, 140)
        b_up = [float(np.tanh((h + hc_hard) / a_hard)) for h in H_hard]
        b_lo = [float(np.tanh((h - hc_hard) / a_hard)) for h in H_hard]

        pts_closed = (
            [axes_hard.c2p(h, b) for h, b in zip(H_hard, b_up)]
            + [axes_hard.c2p(h, b) for h, b in zip(H_hard[::-1], b_lo[::-1])]
        )
        pts_closed.append(pts_closed[0])

        hard_loop = VMobject(color=COLOR_ACCENT, stroke_width=3.0)
        hard_loop.set_points_as_corners(pts_closed)

        hard_app = Text("Hc大, 磁畴壁被钉扎", font_size=24,
                        color=TEXT_SECONDARY, font=CN_FONT,
                        disable_ligatures=True)
        hard_app.next_to(axes_hard, DOWN, buff=0.2)
        hard_use = Text("应用: 永磁体", font_size=22,
                       color=TEXT_SECONDARY, font=CN_FONT,
                       disable_ligatures=True)
        hard_use.next_to(hard_app, DOWN, buff=0.08)

        # 中间分隔
        divider = DashedLine(UP * 3.5, DOWN * 3.5, color=TEXT_SECONDARY,
                             stroke_width=1, stroke_opacity=0.4)
        divider.move_to(LEFT * 0.4)

        # 动画
        self.play(
            Create(axes_soft), Create(axes_hard),
            Write(soft_title), Write(hard_title),
            Write(h_lbl_soft), Write(b_lbl_soft),
            Write(h_lbl_hard), Write(b_lbl_hard),
            FadeIn(divider),
            run_time=0.6,
        )
        self.play(
            Create(soft_upper),
            Create(hard_loop),
            run_time=1.8,
        )
        self.play(FadeIn(soft_app), FadeIn(soft_use),
                  FadeIn(hard_app), FadeIn(hard_use), run_time=0.5)

        self.wait(2.5)
