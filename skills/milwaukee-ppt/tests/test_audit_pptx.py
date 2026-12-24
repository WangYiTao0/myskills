"""测试新版通用自由精排体检脚本 scripts/audit_pptx.py。

验证：
1. 符合无框编辑级规范的自由精排 .pptx 通过 0 高危（不报「正文形状被改过」）。
2. 精准检出：顶部标题右贴边、残留 p:style 默认阴影、正文最小字号过小、文字重叠、
   Banner 外红色超配额、AI 4+ 等宽卡片墙、纯文字说明大表、压页脚 P0。
"""
import sys
import tempfile
from pathlib import Path

from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import audit_pptx as audit  # noqa: E402
import ppt_kit as kit  # noqa: E402


def _rules(issues):
    return {(sev, rule) for sev, _, rule, _, _ in issues}


def test_clean_freeform_passes():
    prs = kit.load_template()
    slide = kit.add_blank_slide(prs)
    kit.fill_banner_titles(slide, "架构总览 / OVERVIEW", "两套工具均限内网运行，数据零出网")
    kit.add_lead(slide, "全部业务数据留存公司内网，无公网入站入口")
    kit.add_hairline(slide, kit.SAFE_L, 2.2, kit.SAFE_W)
    kit.add_textbox(slide, kit.SAFE_L, 2.5, 5.5, 1.2,
                    text="DOC 内部网页门户：仅存导航目录与车间底图，报表权限归 Power BI。",
                    size_pt=12, color=kit.INK, name="Col 1")
    kit.add_textbox(slide, 6.8, 2.5, 5.5, 1.2,
                    text="MS-Launchpad 桌面工具箱：本机处理常规 Excel，仅读写本机与共享盘。",
                    size_pt=12, color=kit.INK, name="Col 2")
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "clean.pptx"
        prs.save(str(p))
        issues = audit.audit_pptx(p)
        assert not issues, f"合格自由精排稿不应报错，实际：{issues}"


def test_detects_right_edge_banner_and_shadow_and_footer():
    prs = kit.load_template()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    # 故意不修 idx=0 右贴边（保留官模原样 13.33"）
    slide.placeholders[0].text = "贴边标题 / TITLE"
    # 故意添加带默认 p:style 阴影的矩形，且压到底部页脚
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.0), Inches(6.8), Inches(3.0), Inches(0.6))
    sh.name = "Bad Shadow Box"
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "bad_geom.pptx"
        prs.save(str(p))
        rules = _rules(audit.audit_pptx(p))
        assert ("P1", "顶部标题右贴边") in rules, rules
        assert ("P1", "残留默认阴影") in rules, rules
        assert ("P0", "压底部版权页脚") in rules, rules


def test_detects_card_wall_and_small_font_and_overlap_and_red_quota():
    prs = kit.load_template()
    slide = kit.add_blank_slide(prs)
    kit.fill_banner_titles(slide, "卡片墙反例 / ANTI-PATTERN", "测试 AI 卡片墙与超红面积")
    # 4 个等宽浅灰框卡片墙
    for i in range(4):
        kit.add_rect(slide, 0.6 + i * 3.0, 1.5, 2.7, 2.0,
                     fill_color=kit.ZONE_BG, line_color=kit.HAIRLINE, name=f"Card {i+1}")
    # 大面积红块超 5%
    kit.add_rect(slide, 0.6, 4.0, 5.0, 2.0, fill_color=kit.RED, name="Huge Red")
    # 极小字号 + 互压文字
    kit.add_textbox(slide, 6.2, 4.2, 3.0, 0.8, text="极小蚂蚁字测试", size_pt=8.5, name="Tiny Text")
    kit.add_textbox(slide, 6.5, 4.3, 3.0, 0.8, text="压住上面文字的文本框", size_pt=12, name="Overlap Text")
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "bad_slop.pptx"
        prs.save(str(p))
        rules = _rules(audit.audit_pptx(p))
        assert ("P1", "疑似 AI 等宽卡片墙") in rules, rules
        assert ("P1", "红色面积超配额") in rules, rules
        assert ("P1", "字号过小") in rules, rules
        assert ("P1", "元素重叠") in rules, rules


def test_detects_text_heavy_table():
    prs = kit.load_template()
    slide = kit.add_blank_slide(prs)
    kit.fill_banner_titles(slide, "纯文字表反例 / TABLE", "测试纯文字大表门禁")
    tbl_sh = slide.shapes.add_table(4, 3, Inches(0.6), Inches(1.5), Inches(12.0), Inches(4.5))
    tbl = tbl_sh.table
    for r in range(4):
        for c in range(3):
            tbl.cell(r, c).text = "这是一段用于充当系统定位说明的长段纯文字描述，完全不适合塞进演示文稿表格里。"
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "bad_table.pptx"
        prs.save(str(p))
        rules = _rules(audit.audit_pptx(p))
        assert ("P1", "纯文字说明大表") in rules, rules


if __name__ == "__main__":
    test_clean_freeform_passes()
    test_detects_right_edge_banner_and_shadow_and_footer()
    test_detects_card_wall_and_small_font_and_overlap_and_red_quota()
    test_detects_text_heavy_table()
    print("test_audit_pptx: ALL PASSED")
