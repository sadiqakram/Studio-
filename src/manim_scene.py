from manim import *
config.pixel_width=1080
config.pixel_height=1920
config.frame_width=9
config.frame_height=16
config.background_color="#F7EFE1"
class Waraqa(Scene):
    def construct(self):
        paper=RoundedRectangle(width=5,height=6,corner_radius=.35,color="#A8B69C",fill_opacity=1)
        title=Text("WaraqaOffice",font="Noto Sans",color="#314A40",font_size=48).next_to(paper,DOWN,buff=.7)
        ar=Text("مكتب ورقة",font="Noto Sans Arabic",color="#314A40",font_size=52).next_to(title,DOWN)
        self.play(FadeIn(paper,shift=UP*.3),run_time=1.2)
        lines=VGroup(*[Line(LEFT*1.5,RIGHT*1.5,color="#314A40") for _ in range(3)]).arrange(DOWN,buff=.55).move_to(paper)
        self.play(LaggedStart(*[Create(x) for x in lines],lag_ratio=.2),FadeIn(title),FadeIn(ar),run_time=1.5)
        self.wait(.5)
