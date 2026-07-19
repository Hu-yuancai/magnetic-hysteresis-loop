"""
s3a_circuit_overview.py — 第三幕第1段(~8s)
电路原理图总览: 贴图展示原理图, 半透明色块框出X/Y两个回路
同时旁边小图放仪器平面图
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
    COLOR_H, COLOR_B, HIGHLIGHT_YELLOW, HIGHLIGHT_BLUE, AXIS_COLOR,
    T_TRANSITION,
)
from utils import setup_scene

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE

ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")


class S3aCircuitOverview(Scene):
    def construct(self):
        setup_scene(self)
        self.show_circuit()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_circuit(self):
        # ── 原理图(主图) ──
        circuit_img = ImageMobject(os.path.join(ASSETS, "磁滞回线原理图.png"))
        circuit_img.scale_to_fit_width(9.5)
        circuit_img.move_to(LEFT * 0.5 + DOWN * 0.1)

        # ── 仪器平面图(右上角小图) ──
        panel_img = ImageMobject(os.path.join(ASSETS, "磁滞回线实验仪.png"))
        panel_img.scale_to_fit_width(3.5)
        panel_img.to_corner(UR, buff=0.3)
        panel_border = SurroundingRectangle(panel_img, color=AXIS_COLOR,
                                            stroke_width=1, buff=0.05)

        self.play(FadeIn(circuit_img), run_time=0.8)
        self.play(FadeIn(panel_img), Create(panel_border), run_time=0.5)

        # ── 半透明高亮: X回路(左侧, 金色) ──
        # 原理图中左回路大约在图片左半部分
        highlight_x = RoundedRectangle(
            width=4.0, height=3.8, corner_radius=0.15,
            color=COLOR_H, fill_color=HIGHLIGHT_YELLOW,
            fill_opacity=0.15, stroke_width=2.5,
        )
        highlight_x.move_to(circuit_img.get_center() + LEFT * 2.2)

        label_x = Text("X通道: Ux∝H", font_size=22, color=COLOR_H,
                       font=CN_FONT, disable_ligatures=True)
        label_x.next_to(highlight_x, DOWN, buff=0.15)

        # ── 半透明高亮: Y回路(右侧, 蓝色) ──
        highlight_y = RoundedRectangle(
            width=4.0, height=3.8, corner_radius=0.15,
            color=COLOR_B, fill_color=HIGHLIGHT_BLUE,
            fill_opacity=0.15, stroke_width=2.5,
        )
        highlight_y.move_to(circuit_img.get_center() + RIGHT * 2.2)

        label_y = Text("Y通道: Uy∝B", font_size=22, color=COLOR_B,
                       font=CN_FONT, disable_ligatures=True)
        label_y.next_to(highlight_y, DOWN, buff=0.15)

        self.play(FadeIn(highlight_x), Write(label_x), run_time=0.8)
        self.play(FadeIn(highlight_y), Write(label_y), run_time=0.8)

        # 底部总结
        summary = Text("两路信号送入示波器XY模式 → 合成磁滞回线",
                       font_size=20, color=TEXT_PRIMARY, font=CN_FONT,
                       disable_ligatures=True)
        summary.to_edge(DOWN, buff=0.35)
        self.play(FadeIn(summary, shift=UP * 0.1), run_time=0.5)

        self.wait(2.5)
