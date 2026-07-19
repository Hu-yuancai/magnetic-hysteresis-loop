"""
test_text_debug.py — 诊断中文渲染问题
对比 Text vs MathTex vs MarkupText 的中文渲染
"""
from manim import *
from manim import config as manim_config

manim_config.background_color = "#F7FAFC"
manim_config.pixel_width = 1920
manim_config.pixel_height = 1080
manim_config.frame_rate = 30


class TestTextDebug(Scene):
    def construct(self):
        title = Text("中文渲染诊断", font_size=36, color=BLACK, font="SimHei")
        title.to_edge(UP, buff=0.3)
        self.add(title)

        entries = VGroup()

        # 1. Text with SimHei
        t1_label = Text("[Text+SimHei]", font_size=16, color=GRAY, font="SimHei")
        t1 = Text("磁滞回线 剩磁Br 矫顽力Hc", font_size=24, color=BLACK,
                  font="SimHei")
        row1 = VGroup(t1_label, t1).arrange(RIGHT, buff=0.3)
        entries.add(row1)

        # 2. Text with SimHei + disable_ligatures
        t2_label = Text("[SimHei+noLig]", font_size=16, color=GRAY, font="SimHei")
        t2 = Text("磁滞回线 剩磁Br 矫顽力Hc", font_size=24, color=BLACK,
                  font="SimHei", disable_ligatures=True)
        row2 = VGroup(t2_label, t2).arrange(RIGHT, buff=0.3)
        entries.add(row2)

        # 3. MarkupText with SimHei
        t3_label = Text("[MarkupText+SimHei]", font_size=16, color=GRAY, font="SimHei")
        t3 = MarkupText(
            '<span font_family="SimHei">磁滞回线 剩磁Br 矫顽力Hc</span>',
            font_size=24, color=BLACK)
        row3 = VGroup(t3_label, t3).arrange(RIGHT, buff=0.3)
        entries.add(row3)

        # 4. Text with Microsoft YaHei
        t4_label = Text("[MSYaHei]", font_size=16, color=GRAY, font="SimHei")
        t4 = Text("磁滞回线 剩磁Br 矫顽力Hc", font_size=24, color=BLACK,
                  font="Microsoft YaHei")
        row4 = VGroup(t4_label, t4).arrange(RIGHT, buff=0.3)
        entries.add(row4)

        # 5. MathTex for Chinese (via \text{})
        t5_label = Text("[MathTex+text]", font_size=16, color=GRAY, font="SimHei")
        t5 = Tex(r"磁滞回线\quad 剩磁$B_r$\quad 矫顽力$H_c$",
                 font_size=24, color=BLACK,
                 tex_template=TexTemplate(
                     preamble=r"\usepackage{ctex}"
                 ))
        row5 = VGroup(t5_label, t5).arrange(RIGHT, buff=0.3)
        entries.add(row5)

        # 6. Pure ASCII with SimHei (control test)
        t6_label = Text("[ASCII control]", font_size=16, color=GRAY, font="SimHei")
        t6 = Text("ABC 123 test", font_size=24, color=BLACK, font="SimHei")
        row6 = VGroup(t6_label, t6).arrange(RIGHT, buff=0.3)
        entries.add(row6)

        # 7. Text with KaiTi
        t7_label = Text("[KaiTi]", font_size=16, color=GRAY, font="SimHei")
        t7 = Text("磁滞回线 剩磁Br 矫顽力Hc", font_size=24, color=BLACK,
                  font="KaiTi")
        row7 = VGroup(t7_label, t7).arrange(RIGHT, buff=0.3)
        entries.add(row7)

        # 8. Text with DengXian
        t8_label = Text("[DengXian]", font_size=16, color=GRAY, font="SimHei")
        t8 = Text("磁滞回线 剩磁Br 矫顽力Hc", font_size=24, color=BLACK,
                  font="DengXian")
        row8 = VGroup(t8_label, t8).arrange(RIGHT, buff=0.3)
        entries.add(row8)

        entries.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        entries.next_to(title, DOWN, buff=0.4)
        self.add(entries)
        self.wait(1)
