"""
s1a_instrument_overview.py — 第一幕第1段(~10s)
仪器全景介绍：展示示波器3D图和实验仪3D图，加粗箭头指向实验仪
"""
import os
import numpy as np
from manim import *
from manim import config as manim_config

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import (
    CN_FONT, BG_COLOR, PIXEL_WIDTH, PIXEL_HEIGHT, FRAME_RATE,
    TEXT_PRIMARY, TEXT_SECONDARY, TITLE_COLOR, AXIS_COLOR,
    COLOR_H, COLOR_B, T_TRANSITION,
)
from utils import setup_scene, make_title

manim_config.background_color = BG_COLOR
manim_config.pixel_width = PIXEL_WIDTH
manim_config.pixel_height = PIXEL_HEIGHT
manim_config.frame_rate = FRAME_RATE

ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")


class S1aInstrumentOverview(Scene):
    def construct(self):
        setup_scene(self)
        self.show_instruments()
        self.play(FadeOut(*self.mobjects), run_time=T_TRANSITION)

    def show_instruments(self):
        # ── 示波器(白色背景版) ──
        scope_img = ImageMobject(
            os.path.join(ASSETS, "示波器3维图-白色背景-去品牌 (1).png"))
        scope_img.scale_to_fit_height(3.8)
        scope_img.move_to(LEFT * 3.5 + DOWN * 0.2)

        scope_label = Text("数字示波器", font_size=26, color=TEXT_PRIMARY,
                           font=CN_FONT, disable_ligatures=True)
        scope_label.next_to(scope_img, DOWN, buff=0.3)

        # ── 实验仪 ──
        exp_img = ImageMobject(os.path.join(ASSETS, "磁滞回线实验仪3维图.png"))
        exp_img.scale_to_fit_height(3.8)
        exp_img.move_to(RIGHT * 3.5 + DOWN * 0.2)

        exp_label = Text("磁滞回线实验仪", font_size=26, color=TEXT_PRIMARY,
                         font=CN_FONT, disable_ligatures=True)
        exp_label.next_to(exp_img, DOWN, buff=0.3)

        # ── 加粗箭头指向实验仪(视觉强调) ──
        emphasis_arrow = Arrow(
            start=RIGHT * 1.0 + UP * 2.8,
            end=RIGHT * 2.5 + UP * 1.8,
            color=COLOR_H, stroke_width=6,
            max_tip_length_to_length_ratio=0.3,
        )

        # ── 动画 ──
        self.play(FadeIn(scope_img, shift=UP * 0.2),
                  Write(scope_label), run_time=1.2)
        self.wait(0.3)

        self.play(FadeIn(exp_img, shift=UP * 0.2),
                  Write(exp_label), run_time=1.2)
        self.wait(0.3)

        self.play(Create(emphasis_arrow), run_time=0.6)
        self.play(
            emphasis_arrow.animate.set_color(COLOR_B), run_time=0.3)
        self.play(
            emphasis_arrow.animate.set_color(COLOR_H), run_time=0.3)

        self.wait(2.0)

        # ── 平滑过渡: 示波器消失，实验仪缩小移到左上角 ──
        self.play(
            FadeOut(scope_img), FadeOut(scope_label),
            FadeOut(emphasis_arrow),
            exp_img.animate.scale(0.4).move_to(LEFT * 5.5 + UP * 3.0),
            FadeOut(exp_label),
            run_time=1.0,
        )
