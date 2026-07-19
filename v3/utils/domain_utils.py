"""
domain_utils.py — Voronoi磁畴可视化
用不规则色块替代箭头阵列，更接近真实磁畴形态
"""
import numpy as np
from manim import *

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import TEXT_PRIMARY, COLOR_B, COLOR_ACCENT, COLOR_SOFT


def _angle_to_color(angle):
    """磁化方向角度映射到颜色
    0 (右) = 蓝, π (左) = 红, ±π/2 = 过渡色
    """
    t = (np.cos(angle) + 1) / 2  # 0~1, 1=右=蓝, 0=左=红
    r = int(197 * (1 - t) + 43 * t)
    g = int(48 * (1 - t) + 108 * t)
    b = int(48 * (1 - t) + 176 * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def make_voronoi_domains(width=5.0, height=4.0, n_cells=25,
                          H_val=0.0, seed=42):
    """生成 Voronoi 磁畴块群组
    H_val=0: 随机方向（退磁态）
    H_val>0: 趋向右对齐（磁化态）
    """
    rng = np.random.default_rng(seed)

    centers_x = rng.uniform(-width / 2, width / 2, n_cells)
    centers_y = rng.uniform(-height / 2, height / 2, n_cells)

    if H_val == 0:
        angles = rng.uniform(-np.pi, np.pi, n_cells)
    else:
        align_strength = min(abs(H_val) / 500.0, 1.0)
        target = 0.0 if H_val > 0 else np.pi
        random_angles = rng.uniform(-np.pi, np.pi, n_cells)
        angles = random_angles * (1 - align_strength) + target * align_strength

    group = VGroup()
    cell_w = width / int(np.sqrt(n_cells))
    cell_h = height / int(np.sqrt(n_cells))

    for i in range(n_cells):
        n_vertices = rng.integers(5, 8)
        base_angles = np.sort(rng.uniform(0, 2 * np.pi, n_vertices))
        radii = rng.uniform(0.3, 0.6, n_vertices) * min(cell_w, cell_h)

        vertices = [
            [centers_x[i] + r * np.cos(a),
             centers_y[i] + r * np.sin(a), 0]
            for a, r in zip(base_angles, radii)
        ]

        poly = Polygon(
            *vertices,
            fill_color=_angle_to_color(angles[i]),
            fill_opacity=0.85,
            stroke_color=TEXT_PRIMARY,
            stroke_width=1.2,
            stroke_opacity=0.4,
        )
        group.add(poly)

    return group


def make_domain_comparison(width=4.0, height=3.5):
    """生成退磁态和饱和态的磁畴对比图组"""
    demag = make_voronoi_domains(
        width=width, height=height, n_cells=20, H_val=0, seed=42)
    saturated = make_voronoi_domains(
        width=width, height=height, n_cells=12, H_val=500, seed=42)
    return demag, saturated
