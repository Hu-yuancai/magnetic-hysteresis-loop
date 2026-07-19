"""
s2b_hysteresis_formation.py — 第二幕第2段(~15s)
磁滞回线的形成(Br, Hc)：
- 左上角常驻线圈小图
- 左侧磁畴箭头阵列与右侧B-H曲线**严格同步联动**
- 磁畴翻转的滞后 = B-H滞后的微观本质
- 标注Br, Hc, 画面定义表格(不念)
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
    HC, H_MAX, BS, BR, A_TANH,
    T_TRANSITION,
)
from utils import setup_scene
from utils.physics_utils import bh_upper, bh_lower

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE


def _coil_icon():
    """左上角常驻线圈图标"""
    ring = Annulus(inner_radius=0.25, outer_radius=0.4,
                  color=AXIS_COLOR, fill_color="#CBD5E0",
                  fill_opacity=0.6, stroke_width=1.5)
    n1_label = Text("N₁", font_size=12, color=COLOR_H, font=CN_FONT,
                    disable_ligatures=True)
    n1_label.next_to(ring, LEFT, buff=0.08)
    n2_label = Text("N₂", font_size=12, color=COLOR_B, font=CN_FONT,
                    disable_ligatures=True)
    n2_label.next_to(ring, RIGHT, buff=0.08)
    icon = VGroup(ring, n1_label, n2_label)
    icon.scale(0.8)
    icon.to_corner(UL, buff=0.4)
    return icon


def _make_domain_grid(rows, cols, angles, center, cell_size=0.38):
    """磁畴箭头网格"""
    group = VGroup()
    for r in range(rows):
        for c in range(cols):
            angle = angles[r, c]
            x = center[0] + (c - (cols - 1) / 2) * cell_size
            y = center[1] + (r - (rows - 1) / 2) * cell_size
            arrow = Arrow(
                start=ORIGIN,
                end=[0.22 * np.cos(angle), 0.22 * np.sin(angle), 0],
                color=COLOR_B, stroke_width=2,
                max_tip_length_to_length_ratio=0.35, buff=0,
            )
            arrow.move_to([x, y, 0])
            group.add(arrow)
    return group


def _domain_angles_for_state(state, rows, cols, rng):
    """根据磁化状态生成磁畴角度阵列
    state: 'saturated_pos', 'br_state', 'hc_state', 'saturated_neg', 'br_neg'
    """
    if state == 'saturated_pos':
        # 全部向右(+x), 微小随机扰动
        return np.zeros((rows, cols)) + rng.uniform(-0.08, 0.08, (rows, cols))
    elif state == 'br_state':
        # H=0但大部分仍向右(剩磁态): ~75%向右, 25%散乱
        angles = np.zeros((rows, cols)) + rng.uniform(-0.3, 0.3, (rows, cols))
        mask = rng.random((rows, cols)) < 0.25
        angles[mask] = rng.uniform(-np.pi, np.pi, mask.sum())
        return angles
    elif state == 'hc_state':
        # B=0(矫顽力态): 约一半向右一半向左, 整体B=0
        angles = np.zeros((rows, cols))
        for r in range(rows):
            for c in range(cols):
                if rng.random() < 0.5:
                    angles[r, c] = rng.uniform(-0.4, 0.4)  # 向右
                else:
                    angles[r, c] = np.pi + rng.uniform(-0.4, 0.4)  # 向左
        return angles
    elif state == 'saturated_neg':
        # 全部向左(-x)
        return np.full((rows, cols), np.pi) + rng.uniform(-0.08, 0.08, (rows, cols))
    elif state == 'partial_return':
        # 从负饱和开始回来, 大部分仍向左
        angles = np.full((rows, cols), np.pi) + rng.uniform(-0.3, 0.3, (rows, cols))
        mask = rng.random((rows, cols)) < 0.25
        angles[mask] = rng.uniform(-0.5, 0.5, mask.sum())
        return angles
    return rng.uniform(-np.pi, np.pi, (rows, cols))


class S2bHysteresisFormation(Scene):
    def construct(self):
        setup_scene(self)
        self.show_loop_formation()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_loop_formation(self):
        # 常驻左上角
        coil_icon = _coil_icon()
        self.add(coil_icon)

        rows, cols = 5, 5
        rng = np.random.default_rng(42)
        grid_center = np.array([-4.5, -0.3, 0])

        # 磁畴区域框
        border = Rectangle(width=cols * 0.38 + 0.4, height=rows * 0.38 + 0.4,
                           color=AXIS_COLOR, stroke_width=1.5)
        border.move_to(grid_center)

        # 右侧B-H坐标轴(完整四象限)
        axes = Axes(
            x_range=[-H_MAX, H_MAX, H_MAX / 2],
            y_range=[-BS * 1.2, BS * 1.2, 0.5],
            x_length=6.5, y_length=4.5,
            axis_config={"color": AXIS_COLOR, "stroke_width": 2,
                         "include_tip": True, "tip_length": 0.12},
            x_axis_config={"include_numbers": False},
            y_axis_config={"include_numbers": False},
        )
        axes.move_to(RIGHT * 1.8 + DOWN * 0.1)
        h_lbl = MathTex("H", font_size=24, color=AXIS_COLOR)
        h_lbl.next_to(axes.x_axis.get_right(), DOWN, buff=0.12)
        b_lbl = MathTex("B", font_size=24, color=AXIS_COLOR)
        b_lbl.next_to(axes.y_axis.get_top(), LEFT, buff=0.12)

        self.play(FadeIn(border), Create(axes),
                  Write(h_lbl), Write(b_lbl), run_time=0.6)

        # ── Phase 1: 从正饱和开始(已经在Bs点) ──
        sat_angles = _domain_angles_for_state('saturated_pos', rows, cols, rng)
        grid = _make_domain_grid(rows, cols, sat_angles, grid_center)
        state_label = Text("饱和", font_size=16, color=COLOR_B,
                           font=CN_FONT, disable_ligatures=True)
        state_label.next_to(border, DOWN, buff=0.15)

        dot = Dot(axes.c2p(H_MAX, bh_upper(H_MAX)), color=COLOR_B, radius=0.1)
        self.play(FadeIn(grid), Write(state_label), FadeIn(dot), run_time=0.5)
        self.wait(0.3)

        # ── Phase 2: 上支 Hmax -> 0 (到达Br) ──
        n_pts_upper1 = 80
        H_seg1 = np.linspace(H_MAX, 0, n_pts_upper1)
        pts_seg1 = [axes.c2p(h, bh_upper(h)) for h in H_seg1]
        curve_seg1 = VMobject(color=CURVE_BLUE, stroke_width=3)
        curve_seg1.set_points_as_corners(pts_seg1)

        br_angles = _domain_angles_for_state('br_state', rows, cols, rng)
        grid_br = _make_domain_grid(rows, cols, br_angles, grid_center)
        br_state_label = Text("H=0, B≠0", font_size=16, color=COLOR_ACCENT,
                              font=CN_FONT, disable_ligatures=True)
        br_state_label.next_to(border, DOWN, buff=0.15)

        # 标注"不走回头路"
        no_return = Text("不走回头路!", font_size=16, color=COLOR_H,
                         font=CN_FONT, disable_ligatures=True)
        no_return.move_to(axes.c2p(H_MAX * 0.3, BS * 0.4))

        self.play(FadeIn(no_return), run_time=0.3)
        self.play(
            Create(curve_seg1),
            dot.animate.move_to(axes.c2p(0, bh_upper(0))),
            ReplacementTransform(grid, grid_br),
            ReplacementTransform(state_label, br_state_label),
            run_time=2.0, rate_func=linear,
        )

        # 标注Br
        br_pt = axes.c2p(0, bh_upper(0))
        br_dot = Dot(br_pt, color=COLOR_ACCENT, radius=0.1)
        br_line = DashedLine(br_pt, axes.c2p(0, 0),
                             color=COLOR_ACCENT, stroke_width=1.5, dash_length=0.1)
        br_label = MathTex(r"B_r", font_size=26, color=COLOR_ACCENT)
        br_label.next_to(br_pt, RIGHT, buff=0.15)
        br_text = Text("剩磁", font_size=16, color=COLOR_ACCENT,
                       font=CN_FONT, disable_ligatures=True)
        br_text.next_to(br_label, RIGHT, buff=0.1)

        self.play(FadeIn(br_dot), Create(br_line),
                  Write(br_label), Write(br_text), run_time=0.6)
        self.wait(0.4)

        # ── Phase 3: 继续到Hc (B=0) ──
        n_pts_upper2 = 50
        H_seg2 = np.linspace(0, -HC, n_pts_upper2)
        pts_seg2 = [axes.c2p(h, bh_upper(h)) for h in H_seg2]
        curve_seg2 = VMobject(color=CURVE_BLUE, stroke_width=3)
        curve_seg2.set_points_as_corners(pts_seg2)

        hc_angles = _domain_angles_for_state('hc_state', rows, cols, rng)
        grid_hc = _make_domain_grid(rows, cols, hc_angles, grid_center)
        hc_state_label = Text("B=0", font_size=16, color=COLOR_ACCENT,
                              font=CN_FONT, disable_ligatures=True)
        hc_state_label.next_to(border, DOWN, buff=0.15)

        self.play(
            Create(curve_seg2),
            dot.animate.move_to(axes.c2p(-HC, 0)),
            ReplacementTransform(grid_br, grid_hc),
            ReplacementTransform(br_state_label, hc_state_label),
            run_time=1.2, rate_func=linear,
        )

        # 标注Hc
        hc_pt = axes.c2p(-HC, 0)
        hc_dot = Dot(hc_pt, color=COLOR_ACCENT, radius=0.1)
        hc_line = DashedLine(hc_pt, axes.c2p(0, 0),
                             color=COLOR_ACCENT, stroke_width=1.5, dash_length=0.1)
        hc_label = MathTex(r"H_c", font_size=26, color=COLOR_ACCENT)
        hc_label.next_to(hc_pt, DOWN, buff=0.15)
        hc_text = Text("矫顽力", font_size=16, color=COLOR_ACCENT,
                       font=CN_FONT, disable_ligatures=True)
        hc_text.next_to(hc_label, RIGHT, buff=0.1)

        self.play(FadeIn(hc_dot), Create(hc_line),
                  Write(hc_label), Write(hc_text), run_time=0.6)
        self.wait(0.3)

        # ── Phase 4: 走完上支剩余 + 下支闭合 ──
        # 上支剩余: -Hc -> -Hmax
        H_seg3 = np.linspace(-HC, -H_MAX, 50)
        pts_seg3 = [axes.c2p(h, bh_upper(h)) for h in H_seg3]
        curve_seg3 = VMobject(color=CURVE_BLUE, stroke_width=3)
        curve_seg3.set_points_as_corners(pts_seg3)

        # 下支: -Hmax -> +Hmax
        H_lower = np.linspace(-H_MAX, H_MAX, 120)
        lower_pts = [axes.c2p(h, bh_lower(h)) for h in H_lower]
        lower_curve = VMobject(color=CURVE_BLUE, stroke_width=3)
        lower_curve.set_points_as_corners(lower_pts)

        neg_sat_angles = _domain_angles_for_state('saturated_neg', rows, cols, rng)
        grid_neg = _make_domain_grid(rows, cols, neg_sat_angles, grid_center)
        close_label = Text("闭合", font_size=16, color=CURVE_BLUE,
                           font=CN_FONT, disable_ligatures=True)
        close_label.next_to(border, DOWN, buff=0.15)

        self.play(FadeOut(no_return), run_time=0.2)
        self.play(
            Create(curve_seg3),
            ReplacementTransform(grid_hc, grid_neg),
            ReplacementTransform(hc_state_label, close_label),
            dot.animate.move_to(axes.c2p(-H_MAX, bh_upper(-H_MAX))),
            run_time=0.8, rate_func=linear,
        )

        # 恢复正饱和
        sat_angles2 = _domain_angles_for_state('saturated_pos', rows, cols, rng)
        grid_final = _make_domain_grid(rows, cols, sat_angles2, grid_center)

        self.play(
            Create(lower_curve),
            ReplacementTransform(grid_neg, grid_final),
            dot.animate.move_to(axes.c2p(H_MAX, bh_lower(H_MAX))),
            run_time=1.5, rate_func=linear,
        )
        self.remove(dot)

        # 定义表格(画面上, 不念)
        defs = VGroup(
            Text("Br: H=0时残留的B", font_size=14, color=TEXT_SECONDARY,
                 font=CN_FONT, disable_ligatures=True),
            Text("Hc: 使B=0所需反向H", font_size=14, color=TEXT_SECONDARY,
                 font=CN_FONT, disable_ligatures=True),
            Text("磁滞: B滞后于H", font_size=14, color=TEXT_SECONDARY,
                 font=CN_FONT, disable_ligatures=True),
        )
        defs.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        defs.to_corner(DR, buff=0.5)
        self.play(FadeIn(defs), run_time=0.5)

        self.wait(1.5)
