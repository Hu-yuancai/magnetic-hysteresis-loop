"""
test_final_chinese.py — 最终中文渲染验证
测试场景中实际使用的所有带Unicode特殊字符的文本
"""
from manim import *
from manim import config as manim_config

manim_config.background_color = "#F7FAFC"
manim_config.pixel_width = 1920
manim_config.pixel_height = 1080
manim_config.frame_rate = 30


class TestFinalChinese(Scene):
    def construct(self):
        title = Text("中文+Unicode符号 最终测试", font_size=32, color=BLACK,
                     font="SimHei")
        title.to_edge(UP, buff=0.2)
        self.add(title)

        entries = VGroup()

        test_texts = [
            ("SimHei", "N₁(励磁) N₂(感应)"),
            ("SimHei", "Ux∝H  Uy∝B"),
            ("SimHei", "面积 ∝ f"),
            ("SimHei", "H↑ 部分对齐"),
            ("SimHei", "正比于H → 接X轴"),
            ("SimHei", "铁磁材料环 + 绕组N₁N₂"),
            ("SimHei", "R₂C太小 倾斜"),
            ("Source Han Sans CN", "N₁(励磁) N₂(感应)"),
            ("Source Han Sans CN", "面积 ∝ f  H↑"),
            ("Microsoft YaHei", "N₁N₂ Ux∝H → 接X轴"),
        ]

        for font_name, text in test_texts:
            label = Text(f"[{font_name}]", font_size=14, color=GRAY,
                         font="SimHei")
            sample = Text(text, font_size=22, color=BLACK,
                          font=font_name, disable_ligatures=True)
            row = VGroup(label, sample).arrange(RIGHT, buff=0.3)
            entries.add(row)

        entries.arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        entries.next_to(title, DOWN, buff=0.3)
        self.add(entries)

        note = Text("如果上面的文字清晰可读(无方框/乱码)，则字体正常",
                    font_size=18, color="#E53E3E", font="SimHei")
        note.to_edge(DOWN, buff=0.3)
        self.add(note)

        self.wait(3)
