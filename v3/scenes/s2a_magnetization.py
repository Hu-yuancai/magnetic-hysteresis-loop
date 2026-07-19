"""
s2a_magnetization.py — 第二幕第1段(~25s)
完整磁滞回线形成过程：
- 先展示环形铁芯实物照片 → 过渡到立体示意图(椭圆透视)
- 示意图上H箭头随右侧曲线同步变化
- 从环上引出磁畴平面图
- 右侧B-H: 起始磁化(蓝) + 磁滞回线(红)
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
from utils.physics_utils import bh_upper, bh_lower, bh_initial

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE

ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

LOOP_RED = "#E53E3E"


def _make_arrow_grid(rows, cols, angles, center, cell_size=0.38,
                     arrow_color=COLOR_B):
    group = VGroup()
    for r in range(rows):
        for c in range(cols):
            angle = angles[r, c]
            x = center[0] + (c - (cols - 1) / 2) * cell_size
            y = center[1] + (r - (rows - 1) / 2) * cell_size
            arrow = Arrow(
                start=ORIGIN,
                end=[0.22 * np.cos(angle), 0.22 * np.sin(angle), 0],
                color=arrow_color, stroke_width=2,
                max_tip_length_to_length_ratio=0.35, buff=0,
            )
            arrow.move_to([x, y, 0])
            group.add(arrow)
    return group


def _domain_angles(state, rows, cols, rng):
    if state == 'random':
        return rng.uniform(-np.pi, np.pi, (rows, cols))
    elif state == 'partial':
        base = rng.uniform(-np.pi, np.pi, (rows, cols))
        return base * 0.35 + rng.uniform(-0.15, 0.15, (rows, cols))
    elif state == 'saturated':
        return np.zeros((rows, cols)) + rng.uniform(-0.06, 0.06, (rows, cols))
    elif state == 'br':
        angles = np.zeros((rows, cols)) + rng.uniform(-0.3, 0.3, (rows, cols))
        mask = rng.random((rows, cols)) < 0.25
        angles[mask] = rng.uniform(-np.pi, np.pi, mask.sum())
        return angles
    elif state == 'hc':
        angles = np.zeros((rows, cols))
        for r in range(rows):
            for c in range(cols):
                if rng.random() < 0.5:
                    angles[r, c] = rng.uniform(-0.4, 0.4)
                else:
                    angles[r, c] = np.pi + rng.uniform(-0.4, 0.4)
        return angles
    elif state == 'saturated_neg':
        return np.full((rows, cols), np.pi) + rng.uniform(-0.06, 0.06, (rows, cols))
    return rng.uniform(-np.pi, np.pi, (rows, cols))


def _make_toroid_3d(center):
    """立体环形铁芯: 椭圆透视 + 线圈真正绕在环上(像弹簧缠绕在甜甜圈上)"""
    cx, cy = center[0], center[1]

    rx_out, ry_out = 1.5, 1.0
    rx_in, ry_in = 0.75, 0.5
    mid_r_x = (rx_out + rx_in) / 2
    mid_r_y = (ry_out + ry_in) / 2
    tube_rx = (rx_out - rx_in) / 2
    tube_ry = (ry_out - ry_in) / 2

    # 环形铁芯主体(后半部分先画, 线圈盖在上面)
    outer = Ellipse(width=3.0, height=2.0, color=AXIS_COLOR, stroke_width=2.5,
                   fill_color="#718096", fill_opacity=0.25)
    outer.move_to(center)
    inner = Ellipse(width=1.5, height=1.0, color=AXIS_COLOR, stroke_width=2.0,
                   fill_color=BG_COLOR, fill_opacity=1.0)
    inner.move_to(center)
    bottom_arc = Arc(radius=1.5, start_angle=PI + 0.3, angle=PI - 0.6,
                    color=AXIS_COLOR, stroke_width=1.5, stroke_opacity=0.4)
    bottom_arc.scale([1.0, 0.67, 1.0]).move_to([cx, cy - 0.2, 0])

    # N1绕组(左侧): 线圈绕在铁芯外面，明显包住环截面
    n1_coils = VGroup()
    n1_start, n1_end = 140, 220  # 在环上的角度范围
    n_turns_1 = 8
    pts_per_turn = 12
    total_pts = n_turns_1 * pts_per_turn
    coil_r = tube_rx * 1.4  # 线圈半径大于管截面，包在外面
    coil_n = tube_ry * 1.4
    for i in range(total_pts):
        t = i / total_pts
        ring_angle = (n1_start + t * (n1_end - n1_start)) * np.pi / 180
        tube_angle = t * n_turns_1 * 2 * np.pi
        mcx = cx + mid_r_x * np.cos(ring_angle)
        mcy = cy + mid_r_y * np.sin(ring_angle)
        rad_x = np.cos(ring_angle)
        rad_y = np.sin(ring_angle)
        offset_r = coil_r * np.cos(tube_angle)
        offset_n = coil_n * np.sin(tube_angle)
        px = mcx + rad_x * offset_r
        py = mcy + rad_y * offset_r + offset_n

        if i > 0:
            seg = Line([prev_x, prev_y, 0], [px, py, 0],
                      color=COLOR_H, stroke_width=2.5)
            n1_coils.add(seg)
        prev_x, prev_y = px, py

    # N2绕组(右侧): 同样包在铁芯外面
    n2_coils = VGroup()
    n2_start, n2_end = -35, 35
    n_turns_2 = 8
    total_pts2 = n_turns_2 * pts_per_turn
    for i in range(total_pts2):
        t = i / total_pts2
        ring_angle = (n2_start + t * (n2_end - n2_start)) * np.pi / 180
        tube_angle = t * n_turns_2 * 2 * np.pi
        mcx = cx + mid_r_x * np.cos(ring_angle)
        mcy = cy + mid_r_y * np.sin(ring_angle)
        rad_x = np.cos(ring_angle)
        rad_y = np.sin(ring_angle)
        offset_r = coil_r * np.cos(tube_angle)
        offset_n = coil_n * np.sin(tube_angle)
        px = mcx + rad_x * offset_r
        py = mcy + rad_y * offset_r + offset_n

        if i > 0:
            seg = Line([prev_x2, prev_y2, 0], [px, py, 0],
                      color=COLOR_B, stroke_width=2.5)
            n2_coils.add(seg)
        prev_x2, prev_y2 = px, py

    # 标签
    n1_lbl = MathTex(r"N_1", font_size=24, color=COLOR_H)
    n1_lbl.move_to([cx - 2.0, cy - 0.3, 0])
    n2_lbl = MathTex(r"N_2", font_size=24, color=COLOR_B)
    n2_lbl.move_to([cx + 2.0, cy - 0.3, 0])

    return VGroup(outer, bottom_arc, inner, n1_coils, n2_coils,
                  n1_lbl, n2_lbl)


class S2aMagnetization(Scene):
    def construct(self):
        setup_scene(self)
        self.show_full_loop()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_full_loop(self):
        rows, cols = 5, 5
        rng = np.random.default_rng(42)
        grid_center = np.array([-4.0, -0.5, 0])
        toroid_center = np.array([-4.0, 2.3, 0])

        # ── Step 0: 先展示实物照片 ──
        ring_img = ImageMobject(os.path.join(ASSETS, "环形铁芯-白色背景.png"))
        ring_img.scale_to_fit_width(3.5)
        ring_img.move_to(LEFT * 4.0 + UP * 2.3)

        caption = Text("环形铁芯样品", font_size=30, color=TEXT_PRIMARY,
                      font=CN_FONT, disable_ligatures=True)
        caption.next_to(ring_img, DOWN, buff=0.12)

        self.play(FadeIn(ring_img), Write(caption), run_time=0.6)
        self.wait(1.0)

        # ── Step 1: 过渡到立体示意图 ──
        toroid = _make_toroid_3d(toroid_center)
        explain = Text("铁磁材料环 + 绕组N₁N₂", font_size=27,
                      color=TEXT_SECONDARY, font=CN_FONT, disable_ligatures=True)
        explain.next_to(toroid, DOWN, buff=0.3)

        self.play(FadeOut(ring_img), FadeOut(caption), run_time=0.4)
        self.play(FadeIn(toroid, lag_ratio=0.02), FadeIn(explain), run_time=0.8)
        self.wait(0.3)

        # ── Step 2: 从环上引出磁畴方块 ──
        border = Rectangle(width=cols * 0.38 + 0.4, height=rows * 0.38 + 0.4,
                           color=AXIS_COLOR, stroke_width=2.0)
        border.move_to(grid_center)

        ring_point = toroid_center + np.array([0.5, -0.7, 0])
        dissect_dot = Dot(ring_point, color=COLOR_ACCENT, radius=0.06)
        dissect_arrow = DashedLine(
            ring_point, border.get_top() + UP * 0.06,
            color=TEXT_SECONDARY, stroke_width=1.5, dash_length=0.06,
        )
        dissect_label = Text("内部磁畴", font_size=24, color=TEXT_SECONDARY,
                            font=CN_FONT, disable_ligatures=True)
        dissect_label.next_to(dissect_arrow, RIGHT, buff=0.05)

        random_angles = _domain_angles('random', rows, cols, rng)
        grid = _make_arrow_grid(rows, cols, random_angles, grid_center)
        state_text = Text("H=0  退磁态", font_size=24, color=TEXT_SECONDARY,
                          font=CN_FONT, disable_ligatures=True)
        state_text.next_to(border, DOWN, buff=0.1)

        self.play(FadeOut(explain), run_time=0.2)
        self.play(
            FadeIn(dissect_dot), Create(dissect_arrow), FadeIn(dissect_label),
            FadeIn(border), FadeIn(grid, lag_ratio=0.02), Write(state_text),
            run_time=0.8,
        )

        # ── 右侧: B-H坐标轴 ──
        axes = Axes(
            x_range=[-H_MAX, H_MAX, H_MAX / 2],
            y_range=[-BS * 1.2, BS * 1.2, 0.5],
            x_length=5.8, y_length=4.5,
            axis_config={"color": AXIS_COLOR, "stroke_width": 2,
                         "include_tip": True, "tip_length": 0.12},
            x_axis_config={"include_numbers": False},
            y_axis_config={"include_numbers": False},
        )
        axes.move_to(RIGHT * 2.8)
        h_lbl = MathTex("H", font_size=28, color=AXIS_COLOR)
        h_lbl.next_to(axes.x_axis.get_right(), DOWN, buff=0.12)
        b_lbl = MathTex("B", font_size=28, color=AXIS_COLOR)
        b_lbl.next_to(axes.y_axis.get_top(), LEFT, buff=0.12)
        tracking_dot = Dot(axes.c2p(0, 0), color=CURVE_BLUE, radius=0.08)

        self.play(Create(axes), Write(h_lbl), Write(b_lbl),
                  FadeIn(tracking_dot), run_time=0.6)
        self.wait(0.3)

        # ══════ Phase 1: 起始磁化(蓝) H: 0→Hmax ══════
        partial_angles = _domain_angles('partial', rows, cols, rng)
        grid_partial = _make_arrow_grid(rows, cols, partial_angles, grid_center)
        state_p1 = Text("H↑  部分对齐", font_size=24, color=COLOR_H,
                       font=CN_FONT, disable_ligatures=True)
        state_p1.next_to(border, DOWN, buff=0.1)

        h_mid = H_MAX * 0.4
        H_seg1 = np.linspace(0, h_mid, 40)
        pts1 = [axes.c2p(h, bh_initial(h)) for h in H_seg1]
        curve1 = VMobject(color=CURVE_BLUE, stroke_width=3)
        curve1.set_points_as_corners(pts1)

        self.play(
            ReplacementTransform(grid, grid_partial),
            ReplacementTransform(state_text, state_p1),
            Create(curve1),
            tracking_dot.animate.move_to(axes.c2p(h_mid, bh_initial(h_mid))),
            run_time=1.5,
        )

        sat_angles = _domain_angles('saturated', rows, cols, rng)
        grid_sat = _make_arrow_grid(rows, cols, sat_angles, grid_center)
        state_sat = Text("饱和", font_size=24, color=COLOR_B,
                        font=CN_FONT, disable_ligatures=True)
        state_sat.next_to(border, DOWN, buff=0.1)

        H_seg2 = np.linspace(h_mid, H_MAX, 40)
        pts2 = [axes.c2p(h, bh_initial(h)) for h in H_seg2]
        curve2 = VMobject(color=CURVE_BLUE, stroke_width=3)
        curve2.set_points_as_corners(pts2)

        bs_line = DashedLine(axes.c2p(-H_MAX, BS), axes.c2p(H_MAX, BS),
                             color=TEXT_SECONDARY, stroke_width=1, dash_length=0.08)
        bs_label = MathTex(r"B_s", font_size=26, color=COLOR_B)
        bs_label.next_to(axes.c2p(H_MAX * 0.7, BS), UP, buff=0.08)
        bs_text = Text("饱和磁感应强度", font_size=18, color=COLOR_B,
                      font=CN_FONT, disable_ligatures=True)
        bs_text.next_to(bs_label, RIGHT, buff=0.08)

        self.play(
            ReplacementTransform(grid_partial, grid_sat),
            ReplacementTransform(state_p1, state_sat),
            Create(curve2), Create(bs_line), Write(bs_label), Write(bs_text),
            tracking_dot.animate.move_to(axes.c2p(H_MAX, bh_initial(H_MAX))),
            run_time=1.5,
        )

        init_label = Text("起始磁化曲线", font_size=28, color=CURVE_BLUE,
                         font=CN_FONT, disable_ligatures=True)
        init_label.move_to(axes.c2p(H_MAX * 0.3, -BS * 0.55))
        self.play(FadeIn(init_label), run_time=0.4)
        self.wait(0.4)

        # ══════ Phase 2: H减小(红) Hmax→0 ══════
        tracking_dot.set_color(LOOP_RED)

        br_angles = _domain_angles('br', rows, cols, rng)
        grid_br = _make_arrow_grid(rows, cols, br_angles, grid_center)
        state_br = Text("H=0  B≠0", font_size=24, color=LOOP_RED,
                       font=CN_FONT, disable_ligatures=True)
        state_br.next_to(border, DOWN, buff=0.1)

        H_seg3 = np.linspace(H_MAX, 0, 60)
        pts3 = [axes.c2p(h, bh_upper(h)) for h in H_seg3]
        curve3 = VMobject(color=LOOP_RED, stroke_width=3)
        curve3.set_points_as_corners(pts3)

        no_return = Text("不走回头路", font_size=28, color=LOOP_RED,
                        font=CN_FONT, disable_ligatures=True)
        no_return.move_to(axes.c2p(H_MAX * 0.5, BS * 0.35))

        self.play(FadeIn(no_return), run_time=0.3)
        self.play(
            ReplacementTransform(grid_sat, grid_br),
            ReplacementTransform(state_sat, state_br),
            Create(curve3),
            tracking_dot.animate.move_to(axes.c2p(0, bh_upper(0))),
            run_time=2.0, rate_func=linear,
        )

        # Br标注
        br_val = bh_upper(0)
        br_dot = Dot(axes.c2p(0, br_val), color=LOOP_RED, radius=0.08)
        br_label = MathTex(r"B_r", font_size=28, color=LOOP_RED)
        br_label.next_to(axes.c2p(0, br_val), RIGHT, buff=0.12)
        br_text = Text("剩磁", font_size=28, color=LOOP_RED,
                      font=CN_FONT, disable_ligatures=True)
        br_text.next_to(br_label, RIGHT, buff=0.06)

        self.play(FadeIn(br_dot), Write(br_label), Write(br_text), run_time=0.6)
        self.wait(0.4)

        # ══════ Phase 3: 反向H(红), 到Hc ══════
        hc_angles = _domain_angles('hc', rows, cols, rng)
        grid_hc = _make_arrow_grid(rows, cols, hc_angles, grid_center)
        state_hc = Text("B=0  需反向H", font_size=24, color=LOOP_RED,
                       font=CN_FONT, disable_ligatures=True)
        state_hc.next_to(border, DOWN, buff=0.1)

        H_seg4 = np.linspace(0, -HC, 40)
        pts4 = [axes.c2p(h, bh_upper(h)) for h in H_seg4]
        curve4 = VMobject(color=LOOP_RED, stroke_width=3)
        curve4.set_points_as_corners(pts4)

        self.play(
            ReplacementTransform(grid_br, grid_hc),
            ReplacementTransform(state_br, state_hc),
            Create(curve4),
            tracking_dot.animate.move_to(axes.c2p(-HC, 0)),
            run_time=1.5, rate_func=linear,
        )

        # Hc标注
        hc_dot = Dot(axes.c2p(-HC, 0), color=LOOP_RED, radius=0.08)
        hc_label = MathTex(r"H_c", font_size=28, color=LOOP_RED)
        hc_label.next_to(axes.c2p(-HC, 0), DOWN, buff=0.15)
        hc_text = Text("矫顽力", font_size=28, color=LOOP_RED,
                      font=CN_FONT, disable_ligatures=True)
        hc_text.next_to(hc_label, LEFT, buff=0.06)

        self.play(FadeIn(hc_dot), Write(hc_label), Write(hc_text), run_time=0.6)
        self.wait(0.4)

        # ══════ Phase 4: 闭合(红) ══════
        self.play(FadeOut(no_return), FadeOut(init_label), run_time=0.3)

        H_seg5 = np.linspace(-HC, -H_MAX, 40)
        pts5 = [axes.c2p(h, bh_upper(h)) for h in H_seg5]
        curve5 = VMobject(color=LOOP_RED, stroke_width=3)
        curve5.set_points_as_corners(pts5)

        neg_angles = _domain_angles('saturated_neg', rows, cols, rng)
        grid_neg = _make_arrow_grid(rows, cols, neg_angles, grid_center)
        state_neg = Text("负饱和", font_size=24, color=COLOR_B,
                        font=CN_FONT, disable_ligatures=True)
        state_neg.next_to(border, DOWN, buff=0.1)

        self.play(
            Create(curve5),
            ReplacementTransform(grid_hc, grid_neg),
            ReplacementTransform(state_hc, state_neg),
            tracking_dot.animate.move_to(axes.c2p(-H_MAX, bh_upper(-H_MAX))),
            run_time=1.0, rate_func=linear,
        )

        # 下支: 使dot跟随曲线同步移动
        H_lower = np.linspace(-H_MAX, H_MAX, 100)
        lower_pts = [axes.c2p(h, bh_lower(h)) for h in H_lower]
        lower_curve = VMobject(color=LOOP_RED, stroke_width=3)
        lower_curve.set_points_as_corners(lower_pts)

        sat_angles2 = _domain_angles('saturated', rows, cols, rng)
        grid_final = _make_arrow_grid(rows, cols, sat_angles2, grid_center)
        state_final = Text("闭合", font_size=24, color=LOOP_RED,
                          font=CN_FONT, disable_ligatures=True)
        state_final.next_to(border, DOWN, buff=0.1)

        self.play(
            Create(lower_curve),
            MoveAlongPath(tracking_dot, lower_curve),
            ReplacementTransform(grid_neg, grid_final),
            ReplacementTransform(state_neg, state_final),
            run_time=2.0, rate_func=linear,
        )

        # 最终标注
        loop_title = Text("磁滞回线", font_size=36, color=LOOP_RED,
                         font=CN_FONT, disable_ligatures=True)
        loop_title.next_to(axes, UP, buff=0.3)

        self.play(Write(loop_title), FadeOut(tracking_dot), run_time=0.6)
        self.wait(2.5)