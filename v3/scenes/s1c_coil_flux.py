"""
s1c_coil_flux.py — 第一幕第3段(~10s)
线圈结构与磁通量概念:
- 环形铁芯图片展示
- Manim绘制截面: N1/N2绕在环上(不是画在旁边)
- 磁感线闭合动画
- 不在此处推导B公式(放在S3c)
"""
import os
import numpy as np
from manim import *
from manim import config as manim_config

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import (
    CN_FONT, BG_COLOR, PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE,
    TEXT_PRIMARY, TEXT_SECONDARY, COLOR_H, COLOR_B, COLOR_ACCENT,
    AXIS_COLOR,
    T_TRANSITION,
)
from utils import setup_scene

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE

ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")


class S1cCoilFlux(Scene):
    def construct(self):
        setup_scene(self)
        self.show_coil_and_flux()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_coil_and_flux(self):
        # ── 环形铁芯图片(左侧) ──
        core_img = ImageMobject(
            os.path.join(ASSETS, "环形铁芯-白色背景.png"))
        core_img.scale_to_fit_height(4.0)
        core_img.move_to(LEFT * 3.5)
        core_border = SurroundingRectangle(
            core_img, color=AXIS_COLOR, stroke_width=1, buff=0.1)

        self.play(FadeIn(core_img), Create(core_border), run_time=0.6)

        # ── 右侧: 环形截面示意(俯视) ──
        ring_center = RIGHT * 2.8
        inner_r, outer_r = 0.9, 1.4

        ring = Annulus(
            inner_radius=inner_r, outer_radius=outer_r,
            color=AXIS_COLOR, fill_color="#A0AEC0",
            fill_opacity=0.25, stroke_width=2,
        )
        ring.move_to(ring_center)

        # ── N1线圈: 绕在环左侧(多个小矩形模拟绕组) ──
        n1_coils = VGroup()
        n1_angles = np.linspace(150, 210, 5) * np.pi / 180
        mid_r = (inner_r + outer_r) / 2
        coil_w = 0.12
        coil_h = outer_r - inner_r + 0.15
        for angle in n1_angles:
            cx = ring_center[0] + mid_r * np.cos(angle)
            cy = ring_center[1] + mid_r * np.sin(angle)
            coil_rect = Rectangle(
                width=coil_w, height=coil_h,
                color=COLOR_H, fill_color=COLOR_H,
                fill_opacity=0.4, stroke_width=1.5,
            )
            coil_rect.move_to([cx, cy, 0])
            coil_rect.rotate(angle - np.pi / 2)
            n1_coils.add(coil_rect)

        n1_label = Text("N₁(励磁)", font_size=20, color=COLOR_H,
                        font=CN_FONT, disable_ligatures=True)
        n1_label.next_to(ring, LEFT, buff=0.6).shift(DOWN * 0.8)
        n1_arrow = Arrow(
            n1_label.get_right(), n1_coils.get_center(),
            color=COLOR_H, stroke_width=1.5, max_tip_length_to_length_ratio=0.2,
        )

        # ── N2线圈: 绕在环右侧 ──
        n2_coils = VGroup()
        n2_angles = np.linspace(-30, 30, 5) * np.pi / 180
        for angle in n2_angles:
            cx = ring_center[0] + mid_r * np.cos(angle)
            cy = ring_center[1] + mid_r * np.sin(angle)
            coil_rect = Rectangle(
                width=coil_w, height=coil_h,
                color=COLOR_B, fill_color=COLOR_B,
                fill_opacity=0.4, stroke_width=1.5,
            )
            coil_rect.move_to([cx, cy, 0])
            coil_rect.rotate(angle - np.pi / 2)
            n2_coils.add(coil_rect)

        n2_label = Text("N₂(感应)", font_size=20, color=COLOR_B,
                        font=CN_FONT, disable_ligatures=True)
        n2_label.next_to(ring, RIGHT, buff=0.6).shift(DOWN * 0.8)
        n2_arrow = Arrow(
            n2_label.get_left(), n2_coils.get_center(),
            color=COLOR_B, stroke_width=1.5, max_tip_length_to_length_ratio=0.2,
        )

        self.play(
            Create(ring),
            LaggedStart(*[FadeIn(c) for c in n1_coils], lag_ratio=0.1),
            LaggedStart(*[FadeIn(c) for c in n2_coils], lag_ratio=0.1),
            run_time=0.8,
        )
        self.play(
            FadeIn(n1_label), Create(n1_arrow),
            FadeIn(n2_label), Create(n2_arrow),
            run_time=0.5,
        )

        # ── 磁感线闭合动画(箭头沿环内部顺时针旋转) ──
        flux_arrows = VGroup()
        n_arrows = 10
        flux_r = (inner_r + outer_r) / 2
        for i in range(n_arrows):
            angle = i * 2 * np.pi / n_arrows
            x = ring_center[0] + flux_r * np.cos(angle)
            y = ring_center[1] + flux_r * np.sin(angle)
            dx = -0.22 * np.sin(angle)
            dy = 0.22 * np.cos(angle)
            arr = Arrow(
                start=[x - dx, y - dy, 0],
                end=[x + dx, y + dy, 0],
                color=COLOR_B, stroke_width=2.0,
                max_tip_length_to_length_ratio=0.4, buff=0,
            )
            flux_arrows.add(arr)

        # N1通电提示
        current_label = Text("i₁通电 →", font_size=18, color=COLOR_H,
                            font=CN_FONT, disable_ligatures=True)
        current_label.next_to(n1_coils, UP, buff=0.3)

        self.play(FadeIn(current_label), run_time=0.3)
        self.play(
            LaggedStart(*[Create(a) for a in flux_arrows], lag_ratio=0.08),
            run_time=1.2,
        )

        # 中心文字: 磁路闭合
        center_note = Text("磁路闭合", font_size=20, color=COLOR_B,
                          font=CN_FONT, disable_ligatures=True)
        center_note.move_to(ring_center)

        self.play(FadeIn(center_note), run_time=0.4)

        # 底部过渡语
        transition = Text(
            "N₁产生H → 铁芯磁化 → N₂感应B的变化",
            font_size=20, color=TEXT_SECONDARY,
            font=CN_FONT, disable_ligatures=True,
        )
        transition.to_edge(DOWN, buff=0.5)
        self.play(FadeIn(transition, shift=UP * 0.1), run_time=0.5)

        self.wait(2.5)
