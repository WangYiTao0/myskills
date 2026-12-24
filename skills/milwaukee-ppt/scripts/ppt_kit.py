#!/usr/bin/env python3
"""Milwaukee 高审美自由精排 PPT 工具库（原生可编辑 python-pptx + Chrome 3x 透明图示）。

职责：
1. 官模 MS_Template.pptx 硬修补：
   - fill_banner_titles(): 复用 idx=0 / idx=10 占位框，修正右缘贴边至 12.77"，纯白无阴影，中英字体统一。
   - make_flat_shape(): 删除新建形状自带的 <p:style>，禁止阴影继承并写入空 <a:effectLst/>，彻底消灭主题默认外阴影。
2. 编辑级无框排版原语：
   - add_textbox() / add_hairline() / add_lead() / add_anchor_bar()
3. 混合视觉渲染管线：
   - render_html_png(): 通过本机 Chrome Headless 3x Retina 输出透明 RGBA PNG。
   - add_crisp_image(): 按真实宽高比无裁切精准嵌入，自动对齐指定区域。
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

SCRIPT_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = SCRIPT_DIR.parent / "assets" / "MS_Template.pptx"

# Milwaukee 工业极简编辑色板（严格 65–70 留白 / 25–30 炭灰 / 2–4 红点缀）
RED = RGBColor(0xDB, 0x01, 0x1C)
INK = RGBColor(0x1F, 0x23, 0x28)
SLATE = RGBColor(0x59, 0x60, 0x6B)
MUTED = RGBColor(0x8C, 0x94, 0x9E)
HAIRLINE = RGBColor(0xDC, 0xE0, 0xE5)
ZONE_BG = RGBColor(0xF5, 0xF6, 0xF8)
STEEL = RGBColor(0x2D, 0x3A, 0x4B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_LATIN = "Arial"
FONT_EA = "Hiragino Sans GB"

# 16:9 画布安全区基准（英寸）
SLIDE_W = 13.3333
SLIDE_H = 7.5
SAFE_L = 0.56
SAFE_R = 12.77
SAFE_W = SAFE_R - SAFE_L  # 12.21"
BANNER_H = 1.00
FOOTER_Y = 7.25

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
]


def load_template(template_path=None):
    """加载官模 MS_Template.pptx，返回 Presentation 对象。"""
    path = Path(template_path) if template_path else TEMPLATE_PATH
    prs = Presentation(str(path))
    # 清空模板自带的示例空白页（如有）
    while len(prs.slides) > 0:
        rId = prs.slides._sldIdLst[0].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[0]
    return prs


def add_blank_slide(prs):
    """基于 Layout 0 (Blank Slide) 新增一页，保留顶部红 Banner、Logo 与底部页脚。"""
    return prs.slides.add_slide(prs.slide_layouts[0])


def set_run_font(run, size_pt, color=INK, bold=False, latin=FONT_LATIN, ea=FONT_EA):
    """统一设置中英文字体、字号、字重与纯色，严格按 OOXML rPr 顺序写入 effectLst 与 a:ea。"""
    run.font.name = latin
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    # 移除旧的 ea / cs / effectLst 再按规范顺序插回（solidFill -> effectLst -> latin -> ea -> cs）
    for tag in ("a:ea", "a:cs", "a:effectLst"):
        old = rPr.find(qn(tag))
        if old is not None:
            rPr.remove(old)
    latin_el = rPr.find(qn("a:latin"))
    eff_el = rPr.makeelement(qn("a:effectLst"))
    if latin_el is not None:
        latin_el.addprevious(eff_el)
        ea_el = rPr.makeelement(qn("a:ea"), {"typeface": ea})
        cs_el = rPr.makeelement(qn("a:cs"), {"typeface": latin})
        latin_el.addnext(ea_el)
        ea_el.addnext(cs_el)
    else:
        rPr.append(eff_el)
        rPr.append(rPr.makeelement(qn("a:ea"), {"typeface": ea}))
        rPr.append(rPr.makeelement(qn("a:cs"), {"typeface": latin}))
    return run


def make_flat_shape(shape):
    """彻底清除 MS_Template.pptx 主题 p:style 阴影与默认填充/描边引用。"""
    sp = shape._element
    style = sp.find(qn("p:style"))
    if style is not None:
        sp.remove(style)
    shape.shadow.inherit = False
    spPr = sp.find(qn("p:spPr"))
    if spPr is not None:
        eff = spPr.find(qn("a:effectLst"))
        if eff is not None:
            eff.clear()
        else:
            spPr.append(spPr.makeelement(qn("a:effectLst")))
    return shape


def _clear_placeholder_lststyle_shadow(ph):
    """清理占位框 lstStyle 里自带的文字 outerShdw（官模 Title 1 坑）。"""
    txBody = ph._element.find(qn("p:txBody"))
    if txBody is None:
        return
    lstStyle = txBody.find(qn("a:lstStyle"))
    if lstStyle is None:
        return
    for shdw in list(lstStyle.iter(qn("a:outerShdw"))):
        parent = shdw.getparent()
        if parent is not None:
            parent.remove(shdw)


def fill_banner_titles(slide, title, subtitle="", right_edge=SAFE_R):
    """填写官模顶部红 Banner 的主/副标题（idx=0 / idx=10），并修正右缘贴边与阴影问题。"""
    # 主标题 idx=0
    ph0 = slide.placeholders[0]
    _clear_placeholder_lststyle_shadow(ph0)
    ph0.left = Inches(2.20)
    ph0.top = Inches(0.11)
    ph0.width = Inches(right_edge - 2.20)
    ph0.height = Inches(0.40)
    tf0 = ph0.text_frame
    tf0.clear()
    tf0.word_wrap = False
    tf0.margin_left = tf0.margin_right = tf0.margin_top = tf0.margin_bottom = Inches(0)
    tf0.vertical_anchor = MSO_ANCHOR.MIDDLE
    p0 = tf0.paragraphs[0]
    p0.alignment = PP_ALIGN.RIGHT
    r0 = p0.add_run()
    r0.text = title
    set_run_font(r0, 21, WHITE, bold=True)

    # 副标题 idx=10
    if 10 in [p.placeholder_format.idx for p in slide.placeholders]:
        ph10 = slide.placeholders[10]
        _clear_placeholder_lststyle_shadow(ph10)
        ph10.left = Inches(2.20)
        ph10.top = Inches(0.51)
        ph10.width = Inches(right_edge - 2.20)
        ph10.height = Inches(0.38)
        tf10 = ph10.text_frame
        tf10.clear()
        tf10.word_wrap = False
        tf10.margin_left = tf10.margin_right = tf10.margin_top = tf10.margin_bottom = Inches(0)
        tf10.vertical_anchor = MSO_ANCHOR.MIDDLE
        p10 = tf10.paragraphs[0]
        p10.alignment = PP_ALIGN.RIGHT
        r10 = p10.add_run()
        r10.text = subtitle
        set_run_font(r10, 14, WHITE, bold=False)


def add_rect(slide, left, top, width, height, fill_color=None, line_color=None,
             line_pt=0.75, name=None):
    """新建无阴影纯平矩形（已调用 make_flat_shape）。"""
    sh = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    make_flat_shape(sh)
    if fill_color is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_color
    else:
        sh.fill.background()
    if line_color is not None:
        sh.line.color.rgb = line_color
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    if name:
        sh.name = name
    return sh


def add_hairline(slide, left, top, width, height=0.01, color=HAIRLINE, name=None):
    """添加极细发丝分割线（水平或垂直），无阴影纯平矩形实现避免箭头/端点畸变。"""
    return add_rect(slide, left, top, width, height, fill_color=color, line_color=None, name=name)


def add_textbox(slide, left, top, width, height, text="", size_pt=12, color=INK,
                bold=False, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
                line_spacing=1.2, name=None):
    """添加干净的原生文本框（默认零内边距，便于精确栅格对齐）。"""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    make_flat_shape(tb)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = valign
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = text
        set_run_font(r, size_pt, color, bold=bold)
    if name:
        tb.name = name
    return tb


def add_lead(slide, text, top=1.22, left=SAFE_L, width=SAFE_W, size_pt=17.5,
             highlight_phrases=None):
    """绘制编辑级 Lead 结论行：左侧 0.06" 品牌红竖线 + 右侧粗体炭黑原生文字。"""
    bar_h = 0.38
    add_rect(slide, left, top + 0.04, 0.06, bar_h, fill_color=RED, name="Lead Accent")
    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top), Inches(width - 0.18), Inches(0.48))
    make_flat_shape(tb)
    tb.name = "Lead"
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT

    if not highlight_phrases:
        r = p.add_run()
        r.text = text
        set_run_font(r, size_pt, INK, bold=True)
        return tb

    # 支持将关键短语以品牌红精准点缀
    remaining = text
    while remaining:
        earliest_idx = len(remaining)
        matched = None
        for ph in highlight_phrases:
            idx = remaining.find(ph)
            if idx != -1 and idx < earliest_idx:
                earliest_idx = idx
                matched = ph
        if matched is None:
            r = p.add_run()
            r.text = remaining
            set_run_font(r, size_pt, INK, bold=True)
            break
        if earliest_idx > 0:
            r = p.add_run()
            r.text = remaining[:earliest_idx]
            set_run_font(r, size_pt, INK, bold=True)
        r = p.add_run()
        r.text = matched
        set_run_font(r, size_pt, RED, bold=True)
        remaining = remaining[earliest_idx + len(matched):]
    return tb


def find_chrome():
    for cand in CHROME_CANDIDATES:
        if cand and os.path.exists(cand):
            return cand
    raise RuntimeError("未找到 Google Chrome / Chromium，无法渲染 3x 透明图示")


def render_html_png(html_content, out_png, width_px, height_px, scale=3):
    """通过本机 Chrome Headless 渲染 HTML/CSS/SVG 为高分透明 RGBA PNG。"""
    chrome = find_chrome()
    out_path = Path(out_png).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html_content)
        html_path = f.name
    try:
        cmd = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={int(width_px)},{int(height_px)}",
            f"--force-device-scale-factor={scale}",
            "--default-background-color=00000000",
            f"--screenshot={out_path}",
            f"file://{html_path}",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"Chrome 渲染失败 (rc={res.returncode}): {res.stderr[:300]}")
        return str(out_path)
    finally:
        if os.path.exists(html_path):
            os.remove(html_path)


def add_crisp_image(slide, img_path, left, top, max_width, max_height,
                    align_x="center", align_y="center", name=None):
    """按图片真实宽高比无裁切精准嵌入指定矩形区域，返回图片形状。"""
    with Image.open(img_path) as im:
        w_px, h_px = im.size
    ratio = w_px / h_px
    box_ratio = max_width / max_height
    if ratio >= box_ratio:
        w = max_width
        h = w / ratio
    else:
        h = max_height
        w = h * ratio

    if align_x == "left":
        x = left
    elif align_x == "right":
        x = left + (max_width - w)
    else:
        x = left + (max_width - w) / 2

    if align_y == "top":
        y = top
    elif align_y == "bottom":
        y = top + (max_height - h)
    else:
        y = top + (max_height - h) / 2

    pic = slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        pic.name = name
    return pic
