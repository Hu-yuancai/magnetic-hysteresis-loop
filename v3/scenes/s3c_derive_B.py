"""
s3c_derive_B.py — 第三幕第3段(~14s)
Y通道推导: B的测量
- 左上: 原理图缩小+Y回路高亮
- 左侧: 环形磁芯动画(N1励磁→H交变→B交变→N2感应)
- 右侧: Y回路电路图 + 完整推导链
"""
import os
import numpy as np
from manim import *
from manim import config as manim_config

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import (
    CN_FONT, BG_COLOR, PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE,
    TEXT_PRIMARY, TEXT_SECONDARY, COLOR_B, COLOR_H, AXIS_COLOR,
    HIGHLIGHT_BLUE, T_TRANSITION,
)
from utils import setup_scene

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE

ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")


class S3cDeriveB(Scene):
    def construct(self):
        setup_scene(self)
        self.derive()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def derive(self):
        # ── 左上: 原理图缩小 + Y回路高亮(包含R2+C全部) ──
        circuit_img = ImageMobject(os.path.join(ASSETS, "磁滞回线原理图.png"))
        circuit_img.scale_to_fit_width(4.5)
        circuit_img.move_to(LEFT * 3.8 + UP * 1.8)

        # Y回路高亮框(覆盖R2、N2、C全部)
        hl_y = RoundedRectangle(
            width=2.2, height=2.5, corner_radius=0.1,
            color=COLOR_B, fill_color=HIGHLIGHT_BLUE,
            fill_opacity=0.2, stroke_width=2,
        )
        hl_y.move_to(circuit_img.get_center() + RIGHT * 0.6 + UP * 0.1)

        self.play(FadeIn(circuit_img), FadeIn(hl_y), run_time=0.6)

        # ── 左下: 环形磁芯动画 + Y回路电路图 并排, 虚线分隔 ──
        ring_center = np.array([-5.0, -1.6, 0])
        ring_group = self._make_ring_animation(ring_center)

        # 箭头从高亮框指向下方
        zoom_arrow = Arrow(
            hl_y.get_bottom(), ring_group.get_top() + UP * 0.1,
            color=COLOR_B, stroke_width=2,
            max_tip_length_to_length_ratio=0.15,
        )
        zoom_label = Text("测量原理", font_size=21, color=TEXT_SECONDARY,
                         font=CN_FONT, disable_ligatures=True)
        zoom_label.next_to(zoom_arrow, RIGHT, buff=0.08)

        # Y回路电路图(并排在环形右侧)
        circuit_y = self._draw_y_loop()
        circuit_y.scale(0.55).move_to(LEFT * 2.0 + DOWN * 1.6)

        # 虚线分隔
        divider = DashedLine(
            LEFT * 3.2 + DOWN * 0.5, LEFT * 3.2 + DOWN * 3.2,
            color=AXIS_COLOR, stroke_width=1, stroke_opacity=0.4,
            dash_length=0.08,
        )

        self.play(
            FadeIn(ring_group),
            Create(zoom_arrow), FadeIn(zoom_label),
            FadeIn(circuit_y, lag_ratio=0.03),
            Create(divider),
            run_time=0.8,
        )

        # 动画: B交变(颜色脉动)
        ring_core = ring_group[0]
        self.play(
            ring_core.animate.set_fill(COLOR_B, opacity=0.5),
            run_time=0.4, rate_func=there_and_back,
        )
        self.play(
            ring_core.animate.set_fill(COLOR_B, opacity=0.5),
            run_time=0.4, rate_func=there_and_back,
        )

        # ── 右侧: 公式推导链 ──
        rx = 2.2

        # 定理名称
        law_name = Text("法拉第电磁感应定律:", font_size=26, color=TEXT_SECONDARY,
                       font=CN_FONT, disable_ligatures=True)
        law_name.move_to([rx, 2.6, 0])

        s1 = MathTex(r"E_2 = N_2 \cdot S \cdot \frac{dB}{dt}",
                     font_size=32, color=TEXT_PRIMARY)
        s1.next_to(law_name, DOWN, buff=0.2)

        s2 = VGroup(
            Text("条件: ", font_size=22, color=TEXT_SECONDARY,
                 font=CN_FONT, disable_ligatures=True),
            MathTex(r"R_2 \gg \frac{1}{\omega C}", font_size=26, color=TEXT_PRIMARY),
        ).arrange(RIGHT, buff=0.1)
        s2.next_to(s1, DOWN, buff=0.2)

        s3 = MathTex(r"I_2 \approx \frac{E_2}{R_2}",
                     font_size=28, color=TEXT_PRIMARY)
        s3.next_to(s2, DOWN, buff=0.2)

        s4 = MathTex(r"U_y = \frac{1}{C} \int I_2 \, dt = \frac{1}{C R_2} \int E_2 \, dt",
                     font_size=26, color=TEXT_PRIMARY)
        s4.next_to(s3, DOWN, buff=0.2)

        s5 = MathTex(r"= \frac{N_2 S}{C R_2} \cdot B",
                     font_size=32, color=COLOR_B)
        s5.next_to(s4, DOWN, buff=0.2)

        box = SurroundingRectangle(s5, color=COLOR_B, buff=0.12,
                                   stroke_width=2.5, corner_radius=0.08)

        conclusion = Text("Uy正比于B → 接Y轴", font_size=26,
                          color=COLOR_B, font=CN_FONT, disable_ligatures=True)
        conclusion.next_to(box, DOWN, buff=0.15)

        # 变量解释(与定律名统一字号)
        var_explain = VGroup(
            MathTex(r"N_2", font_size=26, color=TEXT_SECONDARY),
            Text(": 测量匝数", font_size=26, color=TEXT_SECONDARY,
                 font=CN_FONT, disable_ligatures=True),
            MathTex(r"S", font_size=26, color=TEXT_SECONDARY),
            Text(": 截面积", font_size=26, color=TEXT_SECONDARY,
                 font=CN_FONT, disable_ligatures=True),
        ).arrange(RIGHT, buff=0.12)
        var_explain.next_to(conclusion, DOWN, buff=0.1)

        self.play(Write(law_name), run_time=0.5)
        self.play(Write(s1), run_time=0.8)
        self.play(Write(s2), run_time=0.6)
        self.play(Write(s3), run_time=0.7)
        self.play(Write(s4), run_time=0.8)
        self.play(Write(s5), run_time=0.8)
        self.play(Create(box), FadeIn(conclusion), run_time=0.5)
        self.play(FadeIn(var_explain), run_time=0.4)

        self.wait(2.5)

    def _make_ring_animation(self, center):
        """环形磁芯示意图: 环+N1/N2绕组+磁感线(环内闭合箭头)"""
        # 环形磁芯
        ring = Annulus(inner_radius=0.7, outer_radius=0.95,
                      color=AXIS_COLOR, fill_color="#CBD5E0",
                      fill_opacity=0.3, stroke_width=2)
        ring.move_to(center)

        # N1绕组(左侧，多个小矩形表示缠绕)
        n1_coils = VGroup()
        n1_angles = np.linspace(160, 200, 4) * np.pi / 180
        mid_r = 0.825
        for angle in n1_angles:
            cx = center[0] + mid_r * np.cos(angle)
            cy = center[1] + mid_r * np.sin(angle)
            rect = Rectangle(width=0.08, height=0.3,
                             color=COLOR_H, fill_color=COLOR_H,
                             fill_opacity=0.4, stroke_width=1.2)
            rect.move_to([cx, cy, 0]).rotate(angle - np.pi / 2)
            n1_coils.add(rect)
        n1_label = Text("N₁", font_size=22, color=COLOR_H,
                        font=CN_FONT, disable_ligatures=True)
        n1_label.move_to(center + LEFT * 1.4)

        # N2绕组(右侧)
        n2_coils = VGroup()
        n2_angles = np.linspace(-20, 20, 4) * np.pi / 180
        for angle in n2_angles:
            cx = center[0] + mid_r * np.cos(angle)
            cy = center[1] + mid_r * np.sin(angle)
            rect = Rectangle(width=0.08, height=0.3,
                             color=COLOR_B, fill_color=COLOR_B,
                             fill_opacity=0.4, stroke_width=1.2)
            rect.move_to([cx, cy, 0]).rotate(angle - np.pi / 2)
            n2_coils.add(rect)
        n2_label = Text("N₂", font_size=22, color=COLOR_B,
                        font=CN_FONT, disable_ligatures=True)
        n2_label.move_to(center + RIGHT * 1.4)

        # 磁感线: 环内闭合箭头(顺时针)
        flux_arrows = VGroup()
        n_arrows = 8
        flux_r = 0.825
        for i in range(n_arrows):
            angle = i * 2 * np.pi / n_arrows
            x = center[0] + flux_r * np.cos(angle)
            y = center[1] + flux_r * np.sin(angle)
            dx = -0.15 * np.sin(angle)
            dy = 0.15 * np.cos(angle)
            arr = Arrow(
                start=[x - dx, y - dy, 0],
                end=[x + dx, y + dy, 0],
                color=COLOR_B, stroke_width=1.8,
                max_tip_length_to_length_ratio=0.5, buff=0,
            )
            flux_arrows.add(arr)

        # B标注
        b_text = Text("B(闭合磁感线)", font_size=22, color=COLOR_B,
                      font=CN_FONT, disable_ligatures=True)
        b_text.next_to(ring, DOWN, buff=0.25)

        return VGroup(ring, n1_coils, n1_label, n2_coils, n2_label,
                      flux_arrows, b_text)

    def _draw_y_loop(self):
        """Y通道回路简图(N2-R2-C串联)"""
        lw = 2.0
        lc = AXIS_COLOR
        w, h = 2.5, 3.0

        # N2线圈(顶部)
        n2_center = np.array([0, h/2, 0])
        coil_pts = []
        n_turns = 3
        coil_w = 1.0
        for i in range(n_turns * 4 + 1):
            t = i / (n_turns * 4)
            x_pos = -coil_w/2 + t * coil_w
            y_off = 0.15 * np.sin(t * n_turns * 2 * np.pi)
            coil_pts.append([x_pos, n2_center[1] + y_off, 0])
        coil = VMobject(color=COLOR_B, stroke_width=lw + 0.5)
        coil.set_points_as_corners(coil_pts)
        n2_label = MathTex(r"N_2", font_size=40, color=COLOR_B)
        n2_label.next_to(coil, UP, buff=0.1)

        # R2(右侧)
        r2_center = np.array([w/2, 0, 0])
        r2_box = Rectangle(width=0.3, height=0.8, color=COLOR_B,
                           stroke_width=lw + 0.5)
        r2_box.move_to(r2_center)
        r2_label = MathTex(r"R_2", font_size=40, color=COLOR_B)
        r2_label.next_to(r2_box, RIGHT, buff=0.1)

        # C(底部)
        c_center = np.array([0, -h/2, 0])
        c_line1 = Line(c_center + UP * 0.15, c_center + DOWN * 0.15,
                      color=COLOR_B, stroke_width=lw + 0.5)
        c_line2 = Line(c_center + UP * 0.15 + RIGHT * 0.08,
                      c_center + DOWN * 0.15 + RIGHT * 0.08,
                      color=COLOR_B, stroke_width=lw + 0.5)
        c_lines = VGroup(c_line1, c_line2)
        c_label = MathTex(r"C", font_size=40, color=COLOR_B)
        c_label.next_to(c_lines, UL, buff=0.3)

        # 导线
        wires = VGroup(
            Line([coil_pts[-1][0], coil_pts[-1][1], 0],
                 [w/2, coil_pts[-1][1], 0], color=lc, stroke_width=lw),
            Line([w/2, coil_pts[-1][1], 0],
                 r2_box.get_top(), color=lc, stroke_width=lw),
            Line(r2_box.get_bottom(),
                 [w/2, -h/2, 0], color=lc, stroke_width=lw),
            Line([w/2, -h/2, 0],
                 c_center + RIGHT * 0.12, color=lc, stroke_width=lw),
            Line(c_center + LEFT * 0.04,
                 [-w/2, -h/2, 0], color=lc, stroke_width=lw),
            Line([-w/2, -h/2, 0],
                 [-w/2, h/2, 0], color=lc, stroke_width=lw),
            Line([-w/2, h/2, 0],
                 [coil_pts[0][0], coil_pts[0][1], 0], color=lc, stroke_width=lw),
        )

        # Uy标注
        uy_brace = BraceBetweenPoints(
            c_center + LEFT * 0.6,
            c_center + RIGHT * 0.6,
            direction=DOWN, color=COLOR_B)
        uy_label = MathTex(r"U_y", font_size=40, color=COLOR_B)
        uy_label.next_to(uy_brace, DOWN, buff=0.08)

        return VGroup(wires, coil, n2_label, r2_box, r2_label,
                      c_lines, c_label, uy_brace, uy_label)
