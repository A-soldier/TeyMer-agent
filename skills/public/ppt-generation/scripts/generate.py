"""根据 JSON 计划生成文字排版的 PPTX（无需图片，纯 python-pptx）。

用法：
    python generate.py --plan-file plan.json --output-file out.pptx
"""

import argparse
import json

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ACCENT = RGBColor(0x25, 0x63, 0xEB)
DARK = RGBColor(0x1A, 0x1A, 0x1A)
GRAY = RGBColor(0x66, 0x66, 0x66)


def _add_textbox(slide, left, top, width, height):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    return tf


def generate_ppt(plan_file: str, output_file: str) -> str:
    with open(plan_file, encoding="utf-8") as f:
        plan = json.load(f)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    for s in plan.get("slides", []):
        slide = prs.slides.add_slide(blank)
        stype = s.get("type", "content")
        title = s.get("title", "")

        if stype == "title":
            tf = _add_textbox(slide, Inches(1), Inches(2.6), Inches(11.3), Inches(1.3))
            p = tf.paragraphs[0]
            r = p.add_run()
            r.text = title
            r.font.size = Pt(44)
            r.font.bold = True
            r.font.color.rgb = DARK
            sub = s.get("subtitle", "")
            if sub:
                tf2 = _add_textbox(slide, Inches(1), Inches(4.0), Inches(11.3), Inches(0.9))
                p2 = tf2.paragraphs[0]
                r2 = p2.add_run()
                r2.text = sub
                r2.font.size = Pt(20)
                r2.font.color.rgb = GRAY
        else:
            tf = _add_textbox(slide, Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.9))
            p = tf.paragraphs[0]
            r = p.add_run()
            r.text = title
            r.font.size = Pt(28)
            r.font.bold = True
            r.font.color.rgb = ACCENT

            points = s.get("key_points") or s.get("points") or []
            tf2 = _add_textbox(slide, Inches(0.8), Inches(1.7), Inches(11.7), Inches(5.3))
            for i, pt in enumerate(points):
                p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
                r = p.add_run()
                r.text = "• " + str(pt)
                r.font.size = Pt(18)
                r.font.color.rgb = DARK
                p.space_after = Pt(10)

    prs.save(output_file)
    return output_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="生成文字排版 PPTX")
    parser.add_argument("--plan-file", required=True, help="PPT 计划 JSON 文件路径")
    parser.add_argument("--output-file", required=True, help="输出 PPTX 文件路径")
    args = parser.parse_args()
    out = generate_ppt(args.plan_file, args.output_file)
    print(f"已生成: {out}")
