"""
visual_utils.py — Manim视觉工具函数
坐标轴构建、字幕、布局辅助
"""
import numpy as np
from manim import *

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import (
    CN_FONT, BG_COLOR, TEXT_PRIMARY, TEXT_SECONDARY,
    AXIS_COLOR, TITLE_COLOR, TITLE_BUFF, SUBTITLE_BUFF,
    CONTENT_TOP, CONTENT_BOTTOM, ELEMENT_BUFF,
)


def setup_scene(scene):
    """统一场景初始化：设置浅色背景"""
    bg = Rectangle(
        width=20, height=12,
        fill_color=BG_COLOR, fill_opacity=1,
        stroke_width=0,
    )
    scene.add(bg)
    return bg


def make_title(text, color=None):
    """创建标题文字（安全区顶部）"""
    t = Text(text, font_size=38, color=color or TITLE_COLOR, font=CN_FONT,
             disable_ligatures=True)
    t.to_edge(UP, buff=TITLE_BUFF)
    return t


def make_subtitle(text, color=None, font_size=26):
    """创建底部字幕"""
    s = Text(text, font_size=font_size,
             color=color or TEXT_SECONDARY, font=CN_FONT,
             disable_ligatures=True)
    s.to_edge(DOWN, buff=SUBTITLE_BUFF)
    return s


def make_bh_axes(width=6.0, height=4.5, x_range=None, y_range=None):
    """创建B-H坐标轴"""
    from config import H_MAX, BS
    xr = x_range or [-H_MAX, H_MAX, H_MAX / 2]
    yr = y_range or [-BS * 1.2, BS * 1.2, 0.5]
    axes = Axes(
        x_range=xr, y_range=yr,
        x_length=width, y_length=height,
        axis_config={
            "color": AXIS_COLOR,
            "stroke_width": 2,
            "include_tip": True,
            "tip_length": 0.15,
        },
        x_axis_config={"include_numbers": False},
        y_axis_config={"include_numbers": False},
    )
    h_label = MathTex("H", font_size=26, color=AXIS_COLOR)
    h_label.next_to(axes.x_axis.get_right(), DOWN, buff=0.15)
    b_label = MathTex("B", font_size=26, color=AXIS_COLOR)
    b_label.next_to(axes.y_axis.get_top(), LEFT, buff=0.15)
    return VGroup(axes, h_label, b_label)


def safe_position(mob, reference, direction, buff=None):
    """安全定位：确保不超出内容区域"""
    b = buff or ELEMENT_BUFF
    mob.next_to(reference, direction, buff=b)
    if mob.get_top()[1] > CONTENT_TOP:
        mob.shift(DOWN * (mob.get_top()[1] - CONTENT_TOP + 0.1))
    if mob.get_bottom()[1] < CONTENT_BOTTOM:
        mob.shift(UP * (CONTENT_BOTTOM - mob.get_bottom()[1] + 0.1))
    return mob
