"""
s4e_material_switch.py — 第四幕第5段(~8s)
材料切换对比: 硬磁vs软磁
- 并排或叠加显示两个样品的回线
- 硬磁(宽, 红) vs 软磁(窄, 绿)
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
    COLOR_ACCENT, COLOR_SOFT, AXIS_COLOR,
    BS, BR, H_MAX, T_TRANSITION,
)
from utils import setup_scene, make_bh_axes

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE


class S4eMaterialSwitch(Scene):
    def construct(self):
        setup_scene(self)
        self.show_material_comparison()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_material_comparison(self):
        # ── 标题 ──
        title = Text("不同材料的磁滞回线", font_size=28, color=TITLE_COLOR,
                     font=CN_FONT, disable_ligatures=True)
        title.to_edge(UP, buff=0.4)
        self.play(FadeIn(title), run_time=0.5)

        # ── B-H坐标轴 ──
        axes_group = make_bh_axes(width=7.0, height=5.0)
        axes_group.move_to(DOWN * 0.2)
        self.play(Create(axes_group), run_time=0.8)
        axes = axes_group[0]

        # ── 硬磁材料(宽回线, 大Hc, 大Br) ──
        hc_hard = 250.0  # 大矫顽力
        br_hard = 1.0    # 大剩磁
        a_hard = hc_hard / np.arctanh(br_hard / BS)

        h_hard = np.linspace(H_MAX, -H_MAX, 120)
        b_hard_upper = BS * np.tanh((h_hard + hc_hard) / a_hard)
        h_hard_lower = np.linspace(-H_MAX, H_MAX, 120)
        b_hard_lower = BS * np.tanh((h_hard_lower - hc_hard) / a_hard)

        hard_pts = [axes.c2p(h, b) for h, b in zip(h_hard, b_hard_upper)]
        hard_pts += [axes.c2p(h, b) for h, b in zip(h_hard_lower, b_hard_lower)]

        hard_loop = VMobject(color=COLOR_ACCENT, stroke_width=3)
        hard_loop.set_points_as_corners(hard_pts)

        hard_label = Text("样品1: 硬磁(宽)", font_size=18, color=COLOR_ACCENT,
                         font=CN_FONT, disable_ligatures=True)
        hard_label.to_corner(UR, buff=0.6)

        self.play(Create(hard_loop), FadeIn(hard_label), run_time=1.5)
        self.wait(0.5)

        # ── 软磁材料(窄回线, 小Hc, 小Br) ──
        hc_soft = 50.0   # 小矫顽力
        br_soft = 0.5    # 小剩磁
        a_soft = hc_soft / np.arctanh(br_soft / BS)

        h_soft = np.linspace(H_MAX * 0.6, -H_MAX * 0.6, 120)
        b_soft_upper = BS * np.tanh((h_soft + hc_soft) / a_soft)
        h_soft_lower = np.linspace(-H_MAX * 0.6, H_MAX * 0.6, 120)
        b_soft_lower = BS * np.tanh((h_soft_lower - hc_soft) / a_soft)

        soft_pts = [axes.c2p(h, b) for h, b in zip(h_soft, b_soft_upper)]
        soft_pts += [axes.c2p(h, b) for h, b in zip(h_soft_lower, b_soft_lower)]

        soft_loop = VMobject(color=COLOR_SOFT, stroke_width=3)
        soft_loop.set_points_as_corners(soft_pts)

        soft_label = Text("样品2: 软磁(窄)", font_size=18, color=COLOR_SOFT,
                         font=CN_FONT, disable_ligatures=True)
        soft_label.next_to(hard_label, DOWN, aligned_edge=LEFT, buff=0.2)

        self.play(Create(soft_loop), FadeIn(soft_label), run_time=1.5)

        # ── 对比说明 ──
        notes = VGroup(
            Text("硬磁: Hc大, Br大, 回线宽", font_size=16,
                 color=COLOR_ACCENT, font=CN_FONT, disable_ligatures=True),
            Text("软磁: Hc小, Br小, 回线窄", font_size=16,
                 color=COLOR_SOFT, font=CN_FONT, disable_ligatures=True),
            Text("应用: 硬磁→永磁体, 软磁→变压器铁芯", font_size=14,
                 color=TEXT_SECONDARY, font=CN_FONT, disable_ligatures=True),
        )
        notes.arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        notes.to_corner(DL, buff=0.5)

        self.play(FadeIn(notes, shift=UP * 0.1), run_time=0.6)

        self.wait(2.5)
