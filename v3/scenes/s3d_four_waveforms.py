"""
s3d_four_waveforms.py — 第三幕第4段(~15s)
信号流与XY合成:
- 原理图 + 依次高亮: 信号源、Ux位置、Uy位置
- 波形: Ux(t)∝H, Uy(t)∝B (注意时间顺序和相位!)
- XY合成: 从原点开始走起始磁化曲线→闭合回线
  关键: H第一次=0时, B=Br>0 (剩磁)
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
    AXIS_COLOR, HIGHLIGHT_YELLOW, HIGHLIGHT_BLUE,
    BS, BR, HC, A_TANH, H_MAX, T_TRANSITION,
)
from utils import setup_scene

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE

ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")


class S3dFourWaveforms(Scene):
    def construct(self):
        setup_scene(self)
        self.show_all()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_all(self):
        """原理图居中展示 → 移动到右上 → 左侧波形+右侧XY同步绘制"""
        # ── 原理图居中大图展示 ──
        circuit_img = ImageMobject(os.path.join(ASSETS, "原理图2.png"))
        circuit_img.scale_to_fit_width(8.0)
        circuit_img.move_to(ORIGIN)
        self.play(FadeIn(circuit_img), run_time=0.8)
        self.wait(2.0)

        # ── 原理图缩小并移动到右上角(无切换感) ──
        self.play(
            circuit_img.animate.scale_to_fit_width(4.8).move_to(RIGHT * 3.5 + UP * 1.8),
            run_time=1.0,
        )

        # ── 数据准备 ──
        n_pts = 100
        t_arr = np.linspace(0, 3 * np.pi, n_pts)

        i1_norm = np.sin(t_arr)
        h_norm = i1_norm.copy()
        h_phys = h_norm * H_MAX

        b_phys = np.zeros(n_pts)
        on_initial = True
        for i in range(1, n_pts):
            h = h_phys[i]
            h_prev = h_phys[i - 1]
            if on_initial and h >= h_prev:
                b_phys[i] = BS * np.tanh(h / (A_TANH * 0.8))
            else:
                on_initial = False
                if h < h_prev:
                    b_phys[i] = BS * np.tanh((h + HC) / A_TANH)
                else:
                    b_phys[i] = BS * np.tanh((h - HC) / A_TANH)
        b_norm = b_phys / BS
        uy_norm = b_norm.copy()

        # ── 左侧: 4波形(加大) ──
        tw, th = 4.5, 0.9
        left_x = -3.5

        def make_ax(y_pos):
            ax = Axes(x_range=[0, 1.5, 0.5], y_range=[-1.2, 1.2, 0.5],
                      x_length=tw, y_length=th,
                      axis_config={"color": AXIS_COLOR, "stroke_width": 1.0,
                                   "include_tip": False},
                      x_axis_config={"include_numbers": False},
                      y_axis_config={"include_numbers": False})
            ax.move_to([left_x, y_pos, 0])
            t_lbl = MathTex("t", font_size=14, color=AXIS_COLOR)
            t_lbl.next_to(ax.x_axis.get_right(), DOWN, buff=0.03)
            return ax, t_lbl

        ax_i1, t1 = make_ax(2.2)
        ax_h, t2 = make_ax(0.7)
        ax_b, t3 = make_ax(-0.8)
        ax_uy, t4 = make_ax(-2.3)

        # Y轴标签
        lbl_i1 = MathTex(r"I_1", font_size=18, color=TEXT_PRIMARY)
        lbl_i1.next_to(ax_i1.y_axis.get_top(), RIGHT, buff=0.06)
        lbl_h = MathTex(r"H", font_size=18, color=COLOR_H)
        lbl_h.next_to(ax_h.y_axis.get_top(), RIGHT, buff=0.06)
        lbl_b = MathTex(r"B", font_size=18, color=COLOR_B)
        lbl_b.next_to(ax_b.y_axis.get_top(), RIGHT, buff=0.06)
        lbl_uy = MathTex(r"U_y", font_size=18, color=COLOR_B)
        lbl_uy.next_to(ax_uy.y_axis.get_top(), RIGHT, buff=0.06)

        # 因果箭头
        arr_1 = Arrow(ax_i1.get_bottom(), ax_h.get_top(),
                     color=TEXT_SECONDARY, stroke_width=1.0, buff=0.05,
                     max_tip_length_to_length_ratio=0.25)
        arr_2 = Arrow(ax_h.get_bottom(), ax_b.get_top(),
                     color=TEXT_SECONDARY, stroke_width=1.0, buff=0.05,
                     max_tip_length_to_length_ratio=0.25)
        arr_3 = Arrow(ax_b.get_bottom(), ax_uy.get_top(),
                     color=TEXT_SECONDARY, stroke_width=1.0, buff=0.05,
                     max_tip_length_to_length_ratio=0.25)

        # 公式注释(放在右边空白区, 字体大)
        f1 = MathTex(r"H=\frac{N_1 I_1}{L}", font_size=28, color=COLOR_H)
        f1.next_to(arr_1, RIGHT, buff=0.2)
        f2 = Text("B滞后于H(磁滞)", font_size=20, color=COLOR_B,
                  font=CN_FONT, disable_ligatures=True)
        f2.next_to(arr_2, RIGHT, buff=0.2)
        f3 = MathTex(r"U_y = \frac{N_2 S}{CR_2} B", font_size=26, color=COLOR_B)
        f3.next_to(arr_3, RIGHT, buff=0.2)

        # Ux说明(放在所有曲线正上方)
        note_ux = MathTex(r"U_x = I_1 R_1 \propto H", font_size=26, color=COLOR_H)
        note_ux.next_to(ax_i1, UP, buff=0.15)

        # ── 右下: XY磁滞回线 ──
        ax_xy = Axes(
            x_range=[-1.3, 1.3, 0.5], y_range=[-1.3, 1.3, 0.5],
            x_length=3.5, y_length=2.8,
            axis_config={"color": AXIS_COLOR, "stroke_width": 1.5,
                         "include_tip": True, "tip_length": 0.08},
        )
        ax_xy.move_to(RIGHT * 3.5 + DOWN * 1.8)
        xy_h_lbl = MathTex("H", font_size=16, color=COLOR_H)
        xy_h_lbl.next_to(ax_xy.x_axis.get_right(), DOWN, buff=0.05)
        xy_b_lbl = MathTex("B", font_size=16, color=COLOR_B)
        xy_b_lbl.next_to(ax_xy.y_axis.get_top(), LEFT, buff=0.05)
        xy_title = Text("XY合成", font_size=14, color=TEXT_PRIMARY,
                       font=CN_FONT, disable_ligatures=True)
        xy_title.next_to(ax_xy, UP, buff=0.06)

        # 一次性显示
        all_static = VGroup(
            ax_i1, t1, lbl_i1,
            ax_h, t2, lbl_h,
            ax_b, t3, lbl_b,
            ax_uy, t4, lbl_uy,
            arr_1, arr_2, arr_3,
            f1, f2, f3, note_ux,
            ax_xy, xy_h_lbl, xy_b_lbl, xy_title,
        )
        self.play(FadeIn(all_static), run_time=0.8)

        # ── 波形绘制 ──
        t_norm = t_arr / (3 * np.pi) * 1.5

        path_i1 = VMobject(color=TEXT_PRIMARY, stroke_width=2.0)
        path_i1.set_points_as_corners(
            [ax_i1.c2p(t_norm[i], i1_norm[i]) for i in range(n_pts)])
        path_h = VMobject(color=COLOR_H, stroke_width=2.0)
        path_h.set_points_as_corners(
            [ax_h.c2p(t_norm[i], h_norm[i]) for i in range(n_pts)])
        path_b = VMobject(color=COLOR_B, stroke_width=2.0)
        path_b.set_points_as_corners(
            [ax_b.c2p(t_norm[i], b_norm[i]) for i in range(n_pts)])
        path_uy = VMobject(color=COLOR_B, stroke_width=1.8, stroke_opacity=0.8)
        path_uy.set_points_as_corners(
            [ax_uy.c2p(t_norm[i], uy_norm[i]) for i in range(n_pts)])
        path_xy = VMobject(color=COLOR_ACCENT, stroke_width=2.5)
        path_xy.set_points_as_corners(
            [ax_xy.c2p(h_norm[i], b_norm[i]) for i in range(n_pts)])

        self.play(
            Create(path_i1), Create(path_h),
            Create(path_b), Create(path_uy),
            Create(path_xy),
            run_time=5.0, rate_func=linear,
        )

        # B(t)虚线标注: H=0时B>0
        dashed_h0 = DashedLine(
            ax_b.c2p(0.5, -1.0), ax_b.c2p(0.5, 1.0),
            color=COLOR_ACCENT, stroke_width=1.0, dash_length=0.04,
        )
        self.play(Create(dashed_h0), run_time=0.3)

        # XY标注Br
        idx_h_zero = int(n_pts / 3)
        br_dot = Dot(ax_xy.c2p(0, b_norm[idx_h_zero]),
                     color=COLOR_ACCENT, radius=0.05)
        br_note = MathTex(r"B_r", font_size=16, color=COLOR_ACCENT)
        br_note.next_to(br_dot, UL, buff=0.08)
        self.play(FadeIn(br_dot), Write(br_note), run_time=0.4)

        self.wait(1.5)
