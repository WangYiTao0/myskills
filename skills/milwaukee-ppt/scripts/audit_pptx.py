#!/usr/bin/env python3
"""新版通用几何与反 AI 味体检脚本（面向高审美自由精排 .pptx，不绑定 deck.md 与 12 槽位）。

用法:
    uv run --with python-pptx python3 audit_pptx.py <deck.pptx> [--monthly] [--strict]

分级：
- P0（阻塞交付）：越界、压顶部红 Banner、压底部版权页脚
- P1（高危必改）：顶部标题右贴边、残留主题 p:style/outerShdw 默认阴影、正文贴边、
                 含文字元素/图片/表格互压、文字溢出、Banner 外红色面积超 5%、
                 正文最小字号 < 10pt、疑似 AI 等宽卡片墙/嵌套套娃框、纯文字说明大表
- P2（中危建议）：正文小字号（10–10.9pt）、单页含文字框过载（>18 个）

退出码：默认总为 0（文件打不开时为 1）；加 --strict 时存在 P0/P1 返回 2。
"""
import argparse
import math
import os
import re
import sys
import unicodedata
from collections import defaultdict

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn

EMU_PER_IN = 914400
SLIDE_W_IN = 13.3333
SLIDE_H_IN = 7.5
BANNER_BOTTOM_IN = 1.00
FOOTER_TOP_IN = 7.25
BRAND_RED_HEX = "DB011C"
RED_QUOTA = 0.05
MIN_OVERLAP_IN = 0.03
LINE_HEIGHT = 1.22


def _in(emu):
    return emu / EMU_PER_IN


def _text_width_in(text, size_pt, bold=False):
    """估算单行文字渲染宽度（英寸）：CJK 全角按 1.02 em，拉丁按 0.56 em。"""
    em = size_pt / 72.0
    w = 0.0
    for ch in text:
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            w += 1.02 * em
        elif ch.isupper():
            w += 0.66 * em
        elif ch in "ilI1.,|:; ":
            w += 0.34 * em
        else:
            w += 0.56 * em
    return w * (1.06 if bold else 1.0)


def _shape_box(sh):
    l = _in(sh.left)
    t = _in(sh.top)
    w = _in(sh.width)
    h = _in(sh.height)
    return (l, t, l + w, t + h)


def _is_banner_placeholder(sh):
    if not sh.is_placeholder:
        return False
    idx = sh.placeholder_format.idx
    return idx in (0, 10) and _in(sh.top) < BANNER_BOTTOM_IN


def _is_cover_slide(slide):
    """封面/收尾页（Title Slide layout）不按正文页规则查 Banner 与红面积。"""
    name = (slide.slide_layout.name or "").lower()
    return "title slide" in name


def _iter_leaf_shapes(shapes):
    for sh in shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from _iter_leaf_shapes(sh.shapes)
        else:
            yield sh


def _extract_fill_hex(sh):
    spPr = sh._element.find(qn("p:spPr"))
    if spPr is None:
        return None
    sf = spPr.find(qn("a:solidFill"))
    if sf is None:
        return None
    srgb = sf.find(qn("a:srgbClr"))
    if srgb is not None:
        return (srgb.get("val") or "").upper()
    scheme = sf.find(qn("a:schemeClr"))
    if scheme is not None and scheme.get("val") == "accent1":
        return BRAND_RED_HEX
    return None


def _extract_line_hex(sh):
    spPr = sh._element.find(qn("p:spPr"))
    if spPr is None:
        return None
    ln = spPr.find(qn("a:ln"))
    if ln is None or ln.find(qn("a:noFill")) is not None:
        return None
    sf = ln.find(qn("a:solidFill"))
    if sf is None:
        return None
    srgb = sf.find(qn("a:srgbClr"))
    if srgb is not None:
        return (srgb.get("val") or "").upper()
    scheme = sf.find(qn("a:schemeClr"))
    if scheme is not None and scheme.get("val") == "accent1":
        return BRAND_RED_HEX
    return None


def _has_visible_border(sh):
    return _extract_line_hex(sh) is not None


def _shape_text(sh):
    if not sh.has_text_frame:
        return ""
    return sh.text_frame.text.strip()


def _check_banner_titles(slide_no, slide):
    issues = []
    for sh in slide.shapes:
        if not _is_banner_placeholder(sh):
            continue
        txt = _shape_text(sh)
        if not txt:
            continue
        l, t, r, b = _shape_box(sh)
        r_ins = _in(sh.text_frame.margin_right or 0)
        effective_r = r - r_ins
        if effective_r > 13.05:
            issues.append((
                "P1", f"第 {slide_no} 页", "顶部标题右贴边",
                f"占位框 idx={sh.placeholder_format.idx} 右缘 {effective_r:.2f}\" 贴近画布右边界 13.33\"",
                "收窄占位框宽度使右缘对齐正文区 12.77\"（或设置 margin_right ≥ 0.56\"）"
            ))
    return issues


def _check_bounds_and_margins(slide_no, slide):
    issues = []
    for sh in _iter_leaf_shapes(slide.shapes):
        if _is_banner_placeholder(sh):
            continue
        l, t, r, b = _shape_box(sh)
        w, h = r - l, b - t
        if w <= 0.001 and h <= 0.001:
            continue
        name = sh.name or "Shape"
        # P0 越界
        if l < -0.02 or t < -0.02 or r > SLIDE_W_IN + 0.03 or b > SLIDE_H_IN + 0.03:
            issues.append((
                "P0", f"第 {slide_no} 页", "元素越界",
                f"「{name}」坐标 ({l:.2f}, {t:.2f}, {r:.2f}, {b:.2f}) 超出 13.33\"×7.50\" 画布",
                "收紧坐标至安全区 X:[0.56, 12.77], Y:[1.05, 7.10]"
            ))
            continue
        # P0 压顶部红 Banner
        if t < BANNER_BOTTOM_IN - 0.02:
            issues.append((
                "P0", f"第 {slide_no} 页", "压顶部红 Banner",
                f"「{name}」顶边 {t:.2f}\" 侵入顶部 Banner (0–1.00\")",
                "下移至 Y ≥ 1.05\"，严禁在 Banner 上叠画文本框或形状"
            ))
        # P0 压底部页脚
        if b > FOOTER_TOP_IN + 0.02:
            issues.append((
                "P0", f"第 {slide_no} 页", "压底部版权页脚",
                f"「{name}」底边 {b:.2f}\" 压住底部版权声明 (Y ≥ 7.25\")",
                "上移或压缩高度，保证底边 ≤ 7.10\""
            ))
        # P1 正文贴边（排除极细横线/全幅浅底衬底）
        is_thin_line = h < 0.05 or w < 0.05
        is_bg_zone = (not _shape_text(sh)) and (w * h > 25.0)
        if not is_thin_line and not is_bg_zone:
            if l < 0.35 or r > SLIDE_W_IN - 0.35:
                issues.append((
                    "P1", f"第 {slide_no} 页", "正文贴边",
                    f"「{name}」左右边距过窄 (L={l:.2f}\", R={r:.2f}\")，缺少安全呼吸留白",
                    "调整至左右边距 ≥ 0.45\"（推荐对齐 0.56\"–12.77\" 栅格）"
                ))
    return issues


def _check_shadows(slide_no, slide):
    """检测残留 <p:style>（含 effectRef）或 <a:outerShdw> 默认外阴影。"""
    issues = []
    for sh in _iter_leaf_shapes(slide.shapes):
        if sh.is_placeholder:
            continue
        if sh.shape_type == MSO_SHAPE_TYPE.PICTURE or sh.has_table:
            continue
        el = sh._element
        style = el.find(qn("p:style"))
        has_effect_ref = False
        if style is not None:
            ef = style.find(qn("a:effectRef"))
            if ef is not None and ef.get("idx", "0") != "0":
                has_effect_ref = True
        spPr = el.find(qn("p:spPr"))
        has_outer_shdw = spPr is not None and spPr.find(".//" + qn("a:outerShdw")) is not None
        if has_effect_ref or has_outer_shdw:
            issues.append((
                "P1", f"第 {slide_no} 页", "残留默认阴影",
                f"「{sh.name}」仍保留 p:style effectRef 或 outerShdw，会渲染出脏黑外阴影",
                "调用 make_flat_shape(shape) 删除 <p:style>、设 shadow.inherit=False 并写入空 <a:effectLst/>"
            ))
    return issues


def _check_overlaps(slide_no, slide):
    """通用容器感知重叠检测：任意两个含文字框/图片/表格互压 > 0.03" 报 P1。"""
    issues = []
    items = []
    for sh in _iter_leaf_shapes(slide.shapes):
        if _is_banner_placeholder(sh):
            continue
        l, t, r, b = _shape_box(sh)
        w, h = r - l, b - t
        if w < 0.05 or h < 0.05:
            continue
        has_content = bool(_shape_text(sh)) or sh.shape_type == MSO_SHAPE_TYPE.PICTURE or sh.has_table
        if not has_content:
            continue
        items.append((sh, (l, t, r, b)))

    for i in range(len(items)):
        sh1, b1 = items[i]
        for j in range(i + 1, len(items)):
            sh2, b2 = items[j]
            ox = min(b1[2], b2[2]) - max(b1[0], b2[0])
            oy = min(b1[3], b2[3]) - max(b1[1], b2[1])
            if ox > MIN_OVERLAP_IN and oy > MIN_OVERLAP_IN:
                # 若一方是纯图片背景容器且另一方完全在内部，按图上标注放行；但双文字互压必报
                t1, t2 = bool(_shape_text(sh1)), bool(_shape_text(sh2))
                if not (t1 and t2):
                    a1 = (b1[2] - b1[0]) * (b1[3] - b1[1])
                    a2 = (b2[2] - b2[0]) * (b2[3] - b2[1])
                    big, small = (b1, b2) if a1 >= a2 else (b2, b1)
                    inside = (small[0] >= big[0] - 0.02 and small[1] >= big[1] - 0.02
                              and small[2] <= big[2] + 0.02 and small[3] <= big[3] + 0.02)
                    if inside:
                        continue
                issues.append((
                    "P1", f"第 {slide_no} 页", "元素重叠",
                    f"「{sh1.name}」与「{sh2.name}」重叠 {ox:.2f}\"×{oy:.2f}\"",
                    "拉开间距或调整坐标，确保含文字元素/图片/表格互不挤压"
                ))
    return issues


def _check_text_overflow_and_fonts(slide_no, slide):
    """检查文字溢出估算与最小字号门禁。"""
    issues = []
    text_box_count = 0
    for sh in _iter_leaf_shapes(slide.shapes):
        if _is_banner_placeholder(sh):
            continue
        if sh.has_text_frame:
            txt = _shape_text(sh)
            if not txt:
                continue
            text_box_count += 1
            tf = sh.text_frame
            l, t, r, b = _shape_box(sh)
            avail_w = max(0.1, (r - l) - _in(tf.margin_left or 0) - _in(tf.margin_right or 0))
            avail_h = max(0.1, (b - t) - _in(tf.margin_top or 0) - _in(tf.margin_bottom or 0))
            total_h = 0.0
            min_pt = 999.0
            is_footnote = (t >= 6.80)

            for p in tf.paragraphs:
                p_txt = p.text
                if not p_txt:
                    continue
                # 取该段落最大字号做行高估算，最小字号做底线检查
                max_sz = 12.0
                bold_any = False
                for run in p.runs:
                    if run.font.size:
                        pt = run.font.size.pt
                        max_sz = max(max_sz, pt)
                        if run.text.strip():
                            min_pt = min(min_pt, pt)
                    if run.font.bold:
                        bold_any = True
                if p.font.size:
                    pt = p.font.size.pt
                    max_sz = max(max_sz, pt)
                    min_pt = min(min_pt, pt)
                ls = p.line_spacing if isinstance(p.line_spacing, (int, float)) and p.line_spacing < 4 else LINE_HEIGHT
                lines = 0
                for seg in p_txt.split("\n"):
                    w_est = _text_width_in(seg, max_sz, bold_any)
                    lines += max(1, math.ceil(w_est / avail_w))
                total_h += lines * (max_sz / 72.0) * ls
                if p.space_after:
                    total_h += _in(p.space_after)
                if p.space_before:
                    total_h += _in(p.space_before)

            if total_h > avail_h + 0.14:
                issues.append((
                    "P1", f"第 {slide_no} 页", "文字溢出风险",
                    f"「{sh.name}」估算需高 {total_h:.2f}\"，超出框高 {avail_h:.2f}\"（开头：「{txt[:18]}」）",
                    "精简文字、调高文本框高度或微调行距/字号"
                ))

            if min_pt < 999.0 and not is_footnote:
                if min_pt < 9.5:
                    issues.append((
                        "P1", f"第 {slide_no} 页", "字号过小",
                        f"「{sh.name}」出现 {min_pt:.1f}pt 极小字（底线 ≥ 10pt）",
                        "放大字号至 ≥ 10.5pt，或删减冗余说明"
                    ))
                elif min_pt < 10.5:
                    issues.append((
                        "P2", f"第 {slide_no} 页", "字号偏小",
                        f"「{sh.name}」出现 {min_pt:.1f}pt 小字（正文建议 ≥ 11pt）",
                        "如非图表元数据/标签，建议提升至 11–12pt"
                    ))

    if text_box_count > 18:
        issues.append((
            "P2", f"第 {slide_no} 页", "元素过载",
            f"单页包含 {text_box_count} 个独立文本框（建议 ≤ 18 个）",
            "合并同组段落至同一文本框或精简页面视觉块"
        ))
    return issues


def _check_red_quota(slide_no, slide, monthly=False):
    if monthly:
        return []
    red_area = 0.0
    slide_area = SLIDE_W_IN * SLIDE_H_IN
    for sh in _iter_leaf_shapes(slide.shapes):
        if _is_banner_placeholder(sh):
            continue
        l, t, r, b = _shape_box(sh)
        if t < BANNER_BOTTOM_IN:
            continue
        w, h = max(0.0, r - l), max(0.0, b - t)
        fill_hex = _extract_fill_hex(sh)
        line_hex = _extract_line_hex(sh)
        if fill_hex == BRAND_RED_HEX:
            red_area += w * h
        elif line_hex == BRAND_RED_HEX:
            # 边框按周长 × 线宽估算
            red_area += 2 * (w + h) * (1.5 / 72.0)
    ratio = red_area / slide_area
    if ratio > RED_QUOTA:
        return [(
            "P1", f"第 {slide_no} 页", "红色面积超配额",
            f"Banner 外品牌红面积占 {ratio*100:.1f}%，超过 5.0% 上限",
            "缩减红底色块，仅保留 1–2 处手术刀级重点标注（短锚线/核心数字/边界红线）"
        )]
    return []


def _check_anti_ai_slop(slide_no, slide):
    """反 AI 味静态硬门禁：等宽卡片墙、卡片套娃、纯文字大表。"""
    issues = []
    # 1. 卡片墙 & 嵌套套娃检测
    cards = []
    for sh in _iter_leaf_shapes(slide.shapes):
        if sh.is_placeholder or sh.has_table or sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
            continue
        l, t, r, b = _shape_box(sh)
        if t < BANNER_BOTTOM_IN:
            continue
        w, h = r - l, b - t
        area = w * h
        if area < 0.8 or area > 40.0 or w < 0.8 or h < 0.5:
            continue
        fill_hex = _extract_fill_hex(sh)
        has_border = _has_visible_border(sh)
        # 带可见边框或非纯白底色的独立矩形视为「卡片/色块」
        if has_border or (fill_hex and fill_hex != "FFFFFF"):
            cards.append((sh, (l, t, r, b), area))

    # 1a. 4 个以上面积相近卡片墙
    if len(cards) >= 4:
        areas = sorted(c[2] for c in cards)
        for i in range(len(areas) - 3):
            if areas[i] > 0 and (areas[i + 3] - areas[i]) / areas[i] <= 0.18:
                issues.append((
                    "P1", f"第 {slide_no} 页", "疑似 AI 等宽卡片墙",
                    f"检测到 {len(cards)} 个面积相近的带框/填色矩形，呈典型 AI 模板卡片墙特征",
                    "取消卡片外框，改为无框编辑级排版（留白 + 0.5pt 发丝线 + 非对称视觉重心）"
                ))
                break

    # 1b. 矩形嵌套套娃检测（大卡片内再套小卡片）
    nested_pairs = 0
    for i in range(len(cards)):
        _, b1, a1 = cards[i]
        for j in range(len(cards)):
            if i == j:
                continue
            _, b2, a2 = cards[j]
            if a1 > a2 * 1.4:
                if (b2[0] >= b1[0] + 0.03 and b2[1] >= b1[1] + 0.03
                        and b2[2] <= b1[2] - 0.03 and b2[3] <= b1[3] - 0.03):
                    nested_pairs += 1
    if nested_pairs >= 2:
        issues.append((
            "P1", f"第 {slide_no} 页", "AI 卡片套娃",
            f"检测到 {nested_pairs} 处矩形框嵌套（框中套框）",
            "拍平层级，去框化直接落白底，严禁卡片套娃"
        ))

    # 2. 纯文字说明大表门禁
    for sh in _iter_leaf_shapes(slide.shapes):
        if not sh.has_table:
            continue
        tbl = sh.table
        cell_texts = []
        for row in tbl.rows:
            for cell in row.cells:
                t = cell.text.strip()
                if t:
                    cell_texts.append(t)
        if not cell_texts:
            continue
        total_chars = sum(len(t) for t in cell_texts)
        avg_chars = total_chars / len(cell_texts)
        digit_chars = sum(len(re.findall(r"[0-9%]", t)) for t in cell_texts)
        digit_ratio = digit_chars / max(1, total_chars)
        if (avg_chars > 20 or total_chars > 150) and digit_ratio < 0.15:
            issues.append((
                "P1", f"第 {slide_no} 页", "纯文字说明大表",
                f"表格总字数 {total_chars}、均格 {avg_chars:.1f} 字且数字占比仅 {digit_ratio*100:.0f}%，属文档硬塞表格",
                "改为「视觉化架构/对比示意图 + 无框精炼双栏摘要」，禁以纯文字表充当主视觉"
            ))
    return issues


def audit_pptx(path, monthly=False):
    prs = Presentation(str(path))
    all_issues = []
    for idx, slide in enumerate(prs.slides, 1):
        if _is_cover_slide(slide):
            continue
        all_issues += _check_banner_titles(idx, slide)
        all_issues += _check_bounds_and_margins(idx, slide)
        all_issues += _check_shadows(idx, slide)
        all_issues += _check_overlaps(idx, slide)
        all_issues += _check_text_overflow_and_fonts(idx, slide)
        all_issues += _check_red_quota(idx, slide, monthly=monthly)
        all_issues += _check_anti_ai_slop(idx, slide)
    return all_issues


def main():
    ap = argparse.ArgumentParser(description="Milwaukee 高审美自由精排 PPT 几何与反 AI 味体检")
    ap.add_argument("pptx", help="目标 .pptx 文件路径")
    ap.add_argument("--monthly", action="store_true", help="月报模式（豁免红色面积配额）")
    ap.add_argument("--strict", action="store_true", help="存在 P0/P1 时以非零码 2 退出")
    args = ap.parse_args()

    if not os.path.exists(args.pptx):
        print(f"错误：找不到文件 {args.pptx}", file=sys.stderr)
        sys.exit(1)

    try:
        issues = audit_pptx(args.pptx, monthly=args.monthly)
    except Exception as e:
        print(f"错误：无法解析 {args.pptx}: {e}", file=sys.stderr)
        sys.exit(1)

    counts = defaultdict(int)
    for sev, where, rule, desc, fix in issues:
        counts[sev] += 1
        print(f"[{sev}][{rule}] {where}：{desc} → {fix}")

    p0, p1, p2 = counts["P0"], counts["P1"], counts["P2"]
    if p0 == 0 and p1 == 0 and p2 == 0:
        print("AUDIT OK (P0=0, P1=0, P2=0)")
    else:
        status = "AUDIT OK (无高危)" if (p0 + p1) == 0 else "AUDIT FAIL"
        print(f"{status}: P0={p0}, P1={p1}, P2={p2}")

    if args.strict and (p0 + p1) > 0:
        sys.exit(2)


if __name__ == "__main__":
    main()
