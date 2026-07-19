"""
test_chinese_fonts.py — 测试不同中文字体在Manim中的显示效果
"""
from manim import *
from manim import config as manim_config

manim_config.background_color = "#F7FAFC"
manim_config.pixel_width = 1920
manim_config.pixel_height = 1080
manim_config.frame_rate = 30

FONTS_TO_TEST = [
    "Source Han Sans CN",
    "SimHei",
    "Microsoft YaHei UI",
    "Microsoft YaHei",
    "Noto Sans SC",
    "KaiTi",
    "SimSun",
    "DengXian",
]

TEST_TEXT = "磁滞回线 剩磁Br 矫顽力Hc 铁磁材料"


class TestChineseFonts(Scene):
    def construct(self):
        title = Text("中文字体测试", font_size=36, color=BLACK,
                    font="SimHei")
        title.to_edge(UP, buff=0.3)
        self.add(title)

        entries = VGroup()
        for font_name in FONTS_TO_TEST:
            try:
                label = Text(f"[{font_name}]", font_size=18, color=GRAY,
                            font="SimHei")
                sample = Text(TEST_TEXT, font_size=24, color=BLACK,
                             font=font_name, disable_ligatures=True)
                row = VGroup(label, sample).arrange(RIGHT, buff=0.3)
                entries.add(row)
            except Exception as e:
                label = Text(f"[{font_name}] ERROR: {e}", font_size=16, color=RED,
                            font="SimHei")
                entries.add(label)

        entries.arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        entries.next_to(title, DOWN, buff=0.4)
        self.add(entries)
        self.wait(3)
