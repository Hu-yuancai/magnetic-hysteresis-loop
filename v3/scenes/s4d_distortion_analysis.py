"""
s4d_distortion_analysis.py — 第四幕第4段(~14s)
畸变分析: 物理性畸变 vs 测量性畸变
Part 1 (6s): 物理畸变 - 矩形→椭圆(低频→高频)
Part 2 (8s): 测量畸变 - 三条回线对比(正常/倾斜/局部扭曲)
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
from utils.physics_utils import bh_upper, bh_lower

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE


class S4dDistortionAnalysis(Scene):
    def construct(self):
        setup_scene(self)
        self.show_physical_distortion()
        self.show_measurement_distortion()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_physical_distortion(self):
        """Part 1: 物理性畸变(矩形→椭圆)"""
        # 标题
        title = Text("畸变分析(1): 物理性畸变", font_size=26, color=TITLE_COLOR,
                     font=CN_FONT, disable_ligatures=True)
        title.to_edge(UP, buff=0.4)
        self.play(FadeIn(title), run_time=0.5)

        # 坐标轴
        axes_group = make_bh_axes(width=6.0, height=4.5)
        axes_group.move_to(ORIGIN)
        self.play(Create(axes_group), run_time=0.6)
        axes = axes_group[0]

        # 矩形回线(低频, 接近方形)
        rect_loop = self._make_rectangular_loop(axes)
        rect_label = Text("低频(矩形)", font_size=18, color=COLOR_B,
                         font=CN_FONT, disable_ligatures=True)
        rect_label.to_corner(UL, buff=0.8)

        self.play(Create(rect_loop), FadeIn(rect_label), run_time=1.0)
        self.wait(0.5)

        # 椭圆回线(高频, 变圆滑)
        ellip_loop = self._make_elliptical_loop(axes)
        ellip_label = Text("高频(椭圆)", font_size=18, color=COLOR_ACCENT,
                          font=CN_FONT, disable_ligatures=True)
        ellip_label.next_to(rect_label, DOWN, aligned_edge=LEFT, buff=0.2)

        self.play(
            ReplacementTransform(rect_loop, ellip_loop),
            FadeIn(ellip_label),
            run_time=1.5,
        )

        # 说明文字
        note = Text("物理性畸变: 涡流+畴壁弛豫(真实现象)",
                   font_size=16, color=TEXT_SECONDARY,
                   font=CN_FONT, disable_ligatures=True)
        note.to_edge(DOWN, buff=0.5)
        self.play(FadeIn(note), run_time=0.5)

        self.wait(1.5)

        # 清场
        self.play(FadeOut(VGroup(axes_group, ellip_loop, rect_label,
                                 ellip_label, note, title)), run_time=0.5)

    def show_measurement_distortion(self):
        """Part 2: 测量性畸变(三条回线对比)"""
        # 标题
        title = Text("畸变分析(2): 测量性畸变", font_size=26, color=TITLE_COLOR,
                     font=CN_FONT, disable_ligatures=True)
        title.to_edge(UP, buff=0.4)
        self.play(FadeIn(title), run_time=0.5)

        # 坐标轴
        axes_group = make_bh_axes(width=6.5, height=4.5)
        axes_group.move_to(LEFT * 0.8 + DOWN * 0.1)
        self.play(Create(axes_group), run_time=0.6)
        axes = axes_group[0]

        # 正常回线(蓝色实线)
        normal_loop = self._make_normal_loop(axes)
        normal_label = Text("正常(R₂C合适)", font_size=16, color=COLOR_B,
                           font=CN_FONT, disable_ligatures=True)

        self.play(Create(normal_loop), run_time=1.0)

        # 倾斜/扭结回线(红色虚线, R2C太小)
        tilted_loop = self._make_tilted_loop(axes)
        tilted_loop_dashed = DashedVMobject(tilted_loop, num_dashes=50)
        tilted_label = Text("倾斜(R₂C太小)", font_size=16, color=COLOR_ACCENT,
                           font=CN_FONT, disable_ligatures=True)

        self.play(Create(tilted_loop_dashed), run_time=1.0)

        # 局部畸变回线(紫色虚线, 大电流非正弦)
        local_loop = self._make_locally_distorted_loop(axes)
        local_loop_dashed = DashedVMobject(local_loop, num_dashes=50)
        local_label = Text("局部扭曲(大电流)", font_size=16, color="#805AD5",
                          font=CN_FONT, disable_ligatures=True)

        self.play(Create(local_loop_dashed), run_time=1.0)

        # 图例
        legends = VGroup(normal_label, tilted_label, local_label)
        legends.arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        legends.to_corner(UR, buff=0.5)
        self.play(FadeIn(legends), run_time=0.5)

        # 公式
        formula = MathTex(
            r"\frac{U_{y,\mathrm{out}}}{U_{y,\mathrm{ideal}}} = \frac{1}{\sqrt{1 + \left(\frac{1}{\omega C R_2}\right)^2}}",
            font_size=28, color=TEXT_PRIMARY,
        )
        formula.to_corner(DR, buff=0.6).shift(UP * 0.8)

        self.play(Write(formula), run_time=1.0)

        # 甄别方法
        identify = Text("甄别: 调大R₂C后消失 → 测量问题",
                       font_size=16, color=TEXT_SECONDARY,
                       font=CN_FONT, disable_ligatures=True)
        identify.to_edge(DOWN, buff=0.4)
        self.play(FadeIn(identify), run_time=0.5)

        self.wait(2.0)

    def _make_rectangular_loop(self, axes):
        """矩形回线(低频, 接近方波特性)"""
        h_vals = np.linspace(H_MAX, -H_MAX, 80)
        b_upper = []
        for h in h_vals:
            if h > HC * 0.3:
                b_upper.append(BS * 0.95)
            elif h > -HC * 0.3:
                b_upper.append(BS * 0.95 - (BS * 0.95 - (-BS * 0.95)) *
                              (HC * 0.3 - h) / (HC * 0.6))
            else:
                b_upper.append(-BS * 0.95)

        h_lower = np.linspace(-H_MAX, H_MAX, 80)
        b_lower = []
        for h in h_lower:
            if h < -HC * 0.3:
                b_lower.append(-BS * 0.95)
            elif h < HC * 0.3:
                b_lower.append(-BS * 0.95 + (BS * 0.95 - (-BS * 0.95)) *
                              (h + HC * 0.3) / (HC * 0.6))
            else:
                b_lower.append(BS * 0.95)

        pts = [axes.c2p(h, b) for h, b in zip(h_vals, b_upper)]
        pts += [axes.c2p(h, b) for h, b in zip(h_lower, b_lower)]

        loop = VMobject(color=COLOR_B, stroke_width=2.5)
        loop.set_points_smoothly(pts)
        return loop

    def _make_elliptical_loop(self, axes):
        """椭圆回线(高频, 圆滑)"""
        n_pts = 150
        theta = np.linspace(0, 2 * np.pi, n_pts)
        # 简单椭圆参数方程 + 小扭曲模拟滞后
        h_vals = H_MAX * 0.8 * np.sin(theta)
        b_vals = BS * 0.9 * np.sin(theta - 0.3)  # 相位差模拟滞后

        pts = [axes.c2p(h, b) for h, b in zip(h_vals, b_vals)]

        loop = VMobject(color=COLOR_ACCENT, stroke_width=2.5)
        loop.set_points_smoothly(pts)
        return loop

    def _make_normal_loop(self, axes):
        """正常回线"""
        h_arr = np.linspace(H_MAX, -H_MAX, 100)
        b_upper_arr = [bh_upper(h) for h in h_arr]
        h_lower = np.linspace(-H_MAX, H_MAX, 100)
        b_lower_arr = [bh_lower(h) for h in h_lower]

        pts = [axes.c2p(h, b) for h, b in zip(h_arr, b_upper_arr)]
        pts += [axes.c2p(h, b) for h, b in zip(h_lower, b_lower_arr)]

        loop = VMobject(color=COLOR_B, stroke_width=2.5)
        loop.set_points_as_corners(pts)
        return loop

    def _make_tilted_loop(self, axes):
        """倾斜回线(R2C太小, 混入dB/dt相位误差)"""
        # 模拟: 添加一个H方向的偏移(相当于混入了dB/dt项)
        h_arr = np.linspace(H_MAX, -H_MAX, 100)
        b_upper_arr = [bh_upper(h) for h in h_arr]
        # 添加倾斜: B → B + k*dB/dH*ΔH, 简化为整体H偏移
        h_shifted_upper = h_arr + 80  # 向右偏移

        h_lower = np.linspace(-H_MAX, H_MAX, 100)
        b_lower_arr = [bh_lower(h) for h in h_lower]
        h_shifted_lower = h_lower + 80

        pts = [axes.c2p(h, b) for h, b in zip(h_shifted_upper, b_upper_arr)]
        pts += [axes.c2p(h, b) for h, b in zip(h_shifted_lower, b_lower_arr)]

        loop = VMobject(color=COLOR_ACCENT, stroke_width=2.5)
        loop.set_points_as_corners(pts)
        return loop

    def _make_locally_distorted_loop(self, axes):
        """局部扭曲回线(大电流, 非正弦)"""
        h_arr = np.linspace(H_MAX, -H_MAX, 100)
        b_upper_arr = []
        for h in h_arr:
            b_base = bh_upper(h)
            # 在特定区域添加扭曲
            if -200 < h < 0:
                distort = 0.15 * np.sin((h + 200) / 200 * np.pi * 3)
                b_upper_arr.append(b_base + distort)
            else:
                b_upper_arr.append(b_base)

        h_lower = np.linspace(-H_MAX, H_MAX, 100)
        b_lower_arr = []
        for h in h_lower:
            b_base = bh_lower(h)
            if 0 < h < 200:
                distort = 0.15 * np.sin(h / 200 * np.pi * 3)
                b_lower_arr.append(b_base - distort)
            else:
                b_lower_arr.append(b_base)

        pts = [axes.c2p(h, b) for h, b in zip(h_arr, b_upper_arr)]
        pts += [axes.c2p(h, b) for h, b in zip(h_lower, b_lower_arr)]

        loop = VMobject(color="#805AD5", stroke_width=2.5)
        loop.set_points_as_corners(pts)
        return loop
