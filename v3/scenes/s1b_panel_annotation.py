"""
s1b_panel_annotation.py — 第一幕第2段(~12s)
实验仪平面图标注: 半透明高亮框圈出区域 + 旁边文字说明
不出现具体型号, 只标功能名称
"""
import os
import numpy as np
from manim import *
from manim import config as manim_config

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import (
    CN_FONT, BG_COLOR, PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE,
    TEXT_PRIMARY, TEXT_SECONDARY, COLOR_H, COLOR_B, AXIS_COLOR,
    COLOR_ACCENT, HIGHLIGHT_YELLOW, HIGHLIGHT_BLUE,
    T_TRANSITION,
)
from utils import setup_scene

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE

ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")


class S1bPanelAnnotation(Scene):
    def construct(self):
        setup_scene(self)
        self.annotate_panel()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def annotate_panel(self):
        # 加载实验仪平面图 — 适当大小，不超出画面
        panel = ImageMobject(os.path.join(ASSETS, "磁滞回线实验仪.png"))
        panel.scale_to_fit_width(9.0)
        panel.move_to(ORIGIN)
        self.play(FadeIn(panel), run_time=0.5)

        # 标注定义: (框中心相对位置, 框宽, 框高, 文字, 文字位置偏移, 颜色)
        # 位置基于面板中心的manim坐标偏移，根据实际仪器面板布局
        annotations = [
            # 信号源区域(左侧)
            {
                "box_center": LEFT * 3.2 + UP * 0.3,
                "box_size": (1.8, 1.5),
                "label": "信号源\n20~250Hz",
                "label_offset": LEFT * 1.8 + UP * 1.2,
                "color": COLOR_H,
            },
            # 幅度/频率旋钮
            {
                "box_center": LEFT * 1.5 + DOWN * 0.8,
                "box_size": (2.2, 1.2),
                "label": "幅度/频率\n调节旋钮",
                "label_offset": LEFT * 2.0 + DOWN * 1.5,
                "color": COLOR_H,
            },
            # 样品区域(中间)
            {
                "box_center": UP * 0.5,
                "box_size": (1.6, 1.4),
                "label": "样品1/样品2",
                "label_offset": UP * 2.0,
                "color": TEXT_PRIMARY,
            },
            # R1采样电阻
            {
                "box_center": RIGHT * 1.8 + UP * 0.5,
                "box_size": (1.2, 1.0),
                "label": "R₁(采样电阻)",
                "label_offset": RIGHT * 1.8 + UP * 1.5,
                "color": COLOR_H,
            },
            # R2积分电阻 + C积分电容
            {
                "box_center": RIGHT * 3.5 + UP * 0.5,
                "box_size": (1.8, 1.0),
                "label": "R₂ / C\n(积分回路)",
                "label_offset": RIGHT * 2.0 + UP * 1.5,
                "color": COLOR_B,
            },
            # 输出端口
            {
                "box_center": RIGHT * 3.0 + DOWN * 1.2,
                "box_size": (2.5, 1.0),
                "label": "Ux→X通道\nUy→Y通道",
                "label_offset": RIGHT * 2.2 + DOWN * 1.8,
                "color": COLOR_ACCENT,
            },
        ]

        # 逐个标注: 半透明框 + 连线 + 旁边文字
        for ann in annotations:
            box_center = ann["box_center"]
            bw, bh = ann["box_size"]
            color = ann["color"]

            # 半透明高亮框
            highlight_box = Rectangle(
                width=bw, height=bh,
                color=color, stroke_width=2.5,
                fill_color=color, fill_opacity=0.12,
            )
            highlight_box.move_to(box_center)

            # 文字标签（带背景）
            label = Text(
                ann["label"], font_size=18, color=color,
                font=CN_FONT, disable_ligatures=True,
            )
            label_pos = box_center + ann["label_offset"]
            label.move_to(label_pos)
            label_bg = BackgroundRectangle(
                label, color=BG_COLOR, fill_opacity=0.9, buff=0.1,
            )

            # 连接线（从框边缘到文字）
            connector = Line(
                highlight_box.get_edge_center(
                    self._get_direction(ann["label_offset"])
                ),
                label.get_edge_center(
                    -self._get_direction(ann["label_offset"])
                ),
                color=color, stroke_width=1.5, stroke_opacity=0.6,
            )

            self.play(
                Create(highlight_box),
                FadeIn(label_bg), FadeIn(label),
                Create(connector),
                run_time=0.6,
            )

        self.wait(3.0)

    @staticmethod
    def _get_direction(offset):
        """根据偏移方向返回最近的方向常量"""
        if abs(offset[0]) > abs(offset[1]):
            return RIGHT if offset[0] > 0 else LEFT
        else:
            return UP if offset[1] > 0 else DOWN
