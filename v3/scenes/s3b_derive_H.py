"""
s3b_derive_H.py — 第三幕第2段(~10s)
X通道推导: H的测量
- 左上: 原理图缩小+X回路高亮
- 左下: 仪器面板R1位置高亮
- 主区域: 局部X回路简图 + 公式推导
"""
import os
import numpy as np
from manim import *
from manim import config as manim_config

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import (
    CN_FONT, BG_COLOR, PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE,
    TEXT_PRIMARY, TEXT_SECONDARY, COLOR_H, TITLE_COLOR, AXIS_COLOR,
    HIGHLIGHT_YELLOW, T_TRANSITION,
)
from utils import setup_scene

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE

ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")


class S3bDeriveH(Scene):
    def construct(self):
        setup_scene(self)
        self.derive()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def derive(self):
        # ── 左上: 原理图缩小 + X回路高亮 ──
        circuit_img = ImageMobject(os.path.join(ASSETS, "磁滞回线原理图.png"))
        circuit_img.scale_to_fit_width(4.5)
        circuit_img.move_to(LEFT * 3.8 + UP * 1.8)

        # X回路高亮框(覆盖在缩略原理图左半部分)
        hl_x = RoundedRectangle(
            width=1.8, height=2.0, corner_radius=0.1,
            color=COLOR_H, fill_color=HIGHLIGHT_YELLOW,
            fill_opacity=0.2, stroke_width=2,
        )
        hl_x.move_to(circuit_img.get_center() + LEFT * 0.8)

        self.play(FadeIn(circuit_img), FadeIn(hl_x), run_time=0.6)

        # ── 左下: X回路局部简图(放在原理图下方) ──
        circuit_group = self._draw_x_loop()
        circuit_group.scale(0.65).move_to(LEFT * 3.8 + DOWN * 1.6)

        # 箭头从高亮框指向局部图
        zoom_arrow = Arrow(
            hl_x.get_bottom(), circuit_group.get_top(),
            color=COLOR_H, stroke_width=2,
            max_tip_length_to_length_ratio=0.15,
        )
        zoom_label = Text("局部放大", font_size=21, color=TEXT_SECONDARY,
                         font=CN_FONT, disable_ligatures=True)
        zoom_label.next_to(zoom_arrow, RIGHT, buff=0.08)

        self.play(
            FadeIn(circuit_group, lag_ratio=0.03),
            Create(zoom_arrow), FadeIn(zoom_label),
            run_time=0.8,
        )

        # ── 右侧: 公式推导 ──
        rx = 2.2

        # 定理名称
        law_name = Text("安培环路定律:", font_size=28, color=TEXT_SECONDARY,
                       font=CN_FONT, disable_ligatures=True)
        law_name.move_to([rx, 2.0, 0])

        s1 = MathTex(r"H \cdot L = N_1 \cdot I_1",
                     font_size=36, color=TEXT_PRIMARY)
        s1.next_to(law_name, DOWN, buff=0.25)

        s2 = MathTex(r"U_x = I_1 \cdot R_1 \;\Rightarrow\; I_1 = \frac{U_x}{R_1}",
                     font_size=32, color=TEXT_PRIMARY)
        s2.next_to(s1, DOWN, buff=0.35)

        s3 = MathTex(r"H = \frac{N_1}{L \cdot R_1} \cdot U_x",
                     font_size=40, color=COLOR_H)
        s3.next_to(s2, DOWN, buff=0.45)

        box = SurroundingRectangle(s3, color=COLOR_H, buff=0.15,
                                   stroke_width=2.5, corner_radius=0.08)

        conclusion = Text("Ux正比于H → 接X轴", font_size=24,
                          color=COLOR_H, font=CN_FONT, disable_ligatures=True)
        conclusion.next_to(box, DOWN, buff=0.2)

        # 变量解释(与公式统一字号)
        var_explain = VGroup(
            MathTex(r"L", font_size=28, color=TEXT_SECONDARY),
            Text(": 磁路长度", font_size=24, color=TEXT_SECONDARY,
                 font=CN_FONT, disable_ligatures=True),
            MathTex(r"N_1", font_size=28, color=TEXT_SECONDARY),
            Text(": 励磁匝数", font_size=24, color=TEXT_SECONDARY,
                 font=CN_FONT, disable_ligatures=True),
        ).arrange(RIGHT, buff=0.12)
        var_explain.next_to(conclusion, DOWN, buff=0.15)

        self.play(Write(law_name), run_time=0.5)
        self.play(Write(s1), run_time=0.8)
        self.play(Write(s2), run_time=0.8)
        self.play(Write(s3), run_time=0.8)
        self.play(Create(box), FadeIn(conclusion), run_time=0.5)
        self.play(FadeIn(var_explain), run_time=0.4)

        self.wait(3.0)

    def _draw_x_loop(self):
        """X通道回路简图(信号源-R1-N1串联)"""
        lw = 2.0
        lc = AXIS_COLOR
        w, h = 2.5, 3.5
        tl = np.array([-w/2, h/2, 0])
        tr = np.array([w/2, h/2, 0])
        bl = np.array([-w/2, -h/2, 0])
        br = np.array([w/2, -h/2, 0])

        # 信号源(左边)
        src_center = np.array([-w/2, 0, 0])
        src_circle = Circle(radius=0.3, color=COLOR_H, stroke_width=lw + 0.5)
        src_circle.move_to(src_center)
        src_sym = MathTex(r"\sim", font_size=24, color=COLOR_H)
        src_sym.move_to(src_center)

        # R1(底边)
        r1_center = np.array([0, -h/2, 0])
        r1_box = Rectangle(width=0.8, height=0.3, color=COLOR_H,
                           stroke_width=lw + 0.5)
        r1_box.move_to(r1_center)
        r1_label = MathTex(r"R_1", font_size=42, color=COLOR_H)
        r1_label.next_to(r1_box, DOWN, buff=0.1)

        # N1线圈(右边)
        n1_center = np.array([w/2, 0, 0])
        coil_pts = []
        n_turns = 4
        coil_h = 1.2
        for i in range(n_turns * 4 + 1):
            t = i / (n_turns * 4)
            y_pos = n1_center[1] + coil_h/2 - t * coil_h
            x_off = 0.18 * np.sin(t * n_turns * 2 * np.pi)
            coil_pts.append([n1_center[0] + x_off, y_pos, 0])
        coil = VMobject(color=COLOR_H, stroke_width=lw + 0.5)
        coil.set_points_as_corners(coil_pts)
        n1_label = MathTex(r"N_1", font_size=42, color=COLOR_H)
        n1_label.next_to(coil, RIGHT, buff=0.15)

        # 导线
        wires = VGroup(
            Line(src_center + UP * 0.3, tl, color=lc, stroke_width=lw),
            Line(tl, tr, color=lc, stroke_width=lw),
            Line(tr, [w/2, coil_pts[0][1], 0], color=lc, stroke_width=lw),
            Line([w/2, coil_pts[-1][1], 0], br, color=lc, stroke_width=lw),
            Line(br, r1_box.get_right(), color=lc, stroke_width=lw),
            Line(r1_box.get_left(), bl, color=lc, stroke_width=lw),
            Line(bl, src_center + DOWN * 0.3, color=lc, stroke_width=lw),
        )

        # Ux标注
        ux_brace = BraceBetweenPoints(
            r1_box.get_left() + DOWN * 0.4,
            r1_box.get_right() + DOWN * 0.4,
            direction=DOWN, color=COLOR_H)
        ux_label = MathTex(r"U_x", font_size=42, color=COLOR_H)
        ux_label.next_to(ux_brace, DOWN, buff=0.08)

        return VGroup(wires, src_circle, src_sym, r1_box, r1_label,
                      coil, n1_label, ux_brace, ux_label)
