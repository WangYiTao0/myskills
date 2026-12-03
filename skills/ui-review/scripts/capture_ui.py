#!/usr/bin/env python3
"""UI Review 真实浏览器截图与视觉健康探测脚本（仅依赖 Python 标准库 + Playwright）。

用法示例：
  python3 capture_ui.py --url http://127.0.0.1:3000 --out /tmp/ui-review
  python3 capture_ui.py --url "home=http://127.0.0.1:3000/" --url "detail=http://127.0.0.1:3000/detail" \
    --viewports "desktop:1440x900,mobile:390x844" --out /tmp/ui-review
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def _dedup_name(base: str, seen: set[str]) -> str:
    candidate = base
    suffix = 2
    while candidate in seen:
        candidate = f"{base}_{suffix}"
        suffix += 1
    seen.add(candidate)
    return candidate


def parse_viewports(raw: str) -> list[tuple[str, int, int]]:
    result: list[tuple[str, int, int]] = []
    seen: set[str] = set()
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        if ":" in item:
            name, dims = item.split(":", 1)
        else:
            name, dims = item, item
        m = re.fullmatch(r"(\d+)x(\d+)", dims.strip())
        if not m:
            raise ValueError(f"无效视口格式: {item!r}（期望 name:WxH，如 desktop:1440x900）")
        width, height = int(m.group(1)), int(m.group(2))
        if width <= 0 or height <= 0:
            raise ValueError(f"视口宽高必须大于 0: {item!r}")
        safe_name = _dedup_name(re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip()) or "vp", seen)
        result.append((safe_name, width, height))
    if not result:
        raise ValueError("至少需要一个有效视口")
    return result


def parse_urls(raw_urls: list[str]) -> list[tuple[str, str]]:
    parsed: list[tuple[str, str]] = []
    seen: set[str] = set()
    for idx, entry in enumerate(raw_urls, start=1):
        if "=" in entry and not entry.startswith(("http://", "https://", "file://")):
            name, url = entry.split("=", 1)
        else:
            name, url = f"page{idx}", entry
        safe_name = _dedup_name(re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip()) or f"page{idx}", seen)
        parsed.append((safe_name, url.strip()))
    return parsed


DOM_PROBE_JS = r"""
() => {
  const docEl = document.documentElement;
  const body = document.body;
  const innerWidth = window.innerWidth;
  const clientWidth = (docEl && docEl.clientWidth) ? docEl.clientWidth : innerWidth;
  const scrollWidth = Math.max(docEl ? docEl.scrollWidth : 0, body ? body.scrollWidth : 0);
  const horizontalOverflowPx = Math.max(0, scrollWidth - clientWidth);

  const imgs = Array.from(document.querySelectorAll('img'));
  const brokenImages = imgs
    .filter((img) => {
      const style = window.getComputedStyle(img);
      if (style.display === 'none' || style.visibility === 'hidden') return false;
      return !img.complete || img.naturalWidth === 0;
    })
    .map((img) => ({
      src: img.getAttribute('src') || '',
      alt: img.getAttribute('alt') || '',
    }));

  const zeroSizeCharts = Array.from(document.querySelectorAll('canvas, svg'))
    .filter((el) => {
      const style = window.getComputedStyle(el);
      if (style.display === 'none' || style.visibility === 'hidden') return false;
      const rect = el.getBoundingClientRect();
      const isChartHint = /chart|graph|plot|echart|recharts|canvas/i.test(
        (el.className && el.className.toString ? el.className.toString() : '') + ' ' + (el.id || '')
      );
      return (rect.width === 0 || rect.height === 0) && (el.tagName === 'CANVAS' || isChartHint);
    })
    .map((el) => ({
      tag: el.tagName.toLowerCase(),
      id: el.id || '',
      className: el.className && el.className.toString ? el.className.toString().slice(0, 80) : '',
    }));

  const clippedElements = [];
  const textCandidates = document.querySelectorAll('h1,h2,h3,h4,button,a,th,td,label,span,p');
  for (const el of textCandidates) {
    if (clippedElements.length >= 20) break;
    const style = window.getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden') continue;
    const rect = el.getBoundingClientRect();
    if (rect.width < 10 || rect.height < 8) continue;
    if (
      (style.overflowX === 'hidden' || style.overflow === 'hidden') &&
      el.scrollWidth - el.clientWidth > 6 &&
      style.textOverflow !== 'ellipsis'
    ) {
      const txt = (el.innerText || '').trim().slice(0, 50);
      if (txt) {
        clippedElements.push({
          tag: el.tagName.toLowerCase(),
          text: txt,
          overflowPx: el.scrollWidth - el.clientWidth,
        });
      }
    }
  }

  return {
    title: document.title || '',
    innerWidth,
    clientWidth,
    innerHeight: window.innerHeight,
    scrollWidth,
    scrollHeight: Math.max(docEl ? docEl.scrollHeight : 0, body ? body.scrollHeight : 0),
    horizontalOverflowPx,
    brokenImagesCount: brokenImages.length,
    brokenImages: brokenImages.slice(0, 10),
    zeroSizeChartsCount: zeroSizeCharts.length,
    zeroSizeCharts: zeroSizeCharts.slice(0, 10),
    clippedElementsCount: clippedElements.length,
    clippedElements: clippedElements.slice(0, 10),
  };
}
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture UI screenshots and visual health probes via Playwright.")
    parser.add_argument("--url", action="append", required=True, help="目标 URL，可多次指定，支持 name=url 格式")
    parser.add_argument("--out", required=True, help="截图与 manifest.json 输出目录")
    parser.add_argument(
        "--viewports",
        default="desktop:1440x900,mobile:390x844",
        help="逗号分隔的视口列表（默认 desktop:1440x900,mobile:390x844）",
    )
    parser.add_argument("--wait-ms", type=int, default=800, help="页面加载稳定后额外等待毫秒数（默认 800）")
    parser.add_argument("--wait-selector", default="", help="可选：截图前等待出现的 CSS 选择器")
    parser.add_argument("--timeout-ms", type=int, default=20000, help="单页加载超时毫秒数（默认 20000）")
    parser.add_argument("--color-scheme", choices=["light", "dark", "no-preference"], default="light")
    args = parser.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(
            "错误：当前 Python 环境未安装 playwright。请先运行 `pip install playwright && playwright install chromium`。",
            file=sys.stderr,
        )
        return 2

    try:
        viewports = parse_viewports(args.viewports)
        urls = parse_urls(args.url)
    except ValueError as exc:
        print(f"参数错误：{exc}", file=sys.stderr)
        return 2

    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest: dict[str, Any] = {
        "out_dir": str(out_dir),
        "captures": [],
        "summary": {
            "total_captures": 0,
            "failed_captures": 0,
            "total_console_errors": 0,
            "total_page_errors": 0,
            "total_failed_requests": 0,
            "captures_with_horizontal_overflow": 0,
            "total_broken_images": 0,
            "total_zero_size_charts": 0,
        },
    }

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True)
        except Exception as exc1:
            try:
                browser = p.chromium.launch(channel="chrome", headless=True)
            except Exception as exc2:
                print(
                    f"错误：无法启动无头 Chromium/Chrome（请先运行 `playwright install chromium`）。详情：{exc1} | {exc2}",
                    file=sys.stderr,
                )
                return 2

        try:
            for page_name, url in urls:
                for vp_name, width, height in viewports:
                    context = browser.new_context(
                        viewport={"width": width, "height": height},
                        color_scheme=args.color_scheme,
                        device_scale_factor=2 if width <= 480 else 1,
                    )
                    console_errors: list[str] = []
                    page_errors: list[str] = []
                    failed_requests: list[dict[str, Any]] = []
                    status_code = None
                    load_error = None
                    vp_png = out_dir / f"{page_name}_{vp_name}_viewport.png"
                    full_png = out_dir / f"{page_name}_{vp_name}_full.png"
                    vp_saved: str | None = None
                    full_saved: str | None = None
                    probe: dict[str, Any] = {}

                    try:
                        page = context.new_page()
                        page.on(
                            "console",
                            lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
                        )
                        page.on("pageerror", lambda err: page_errors.append(str(err)))
                        page.on(
                            "response",
                            lambda res: failed_requests.append({"url": res.url, "status": res.status})
                            if res.status >= 400
                            else None,
                        )
                        page.on(
                            "requestfailed",
                            lambda req: failed_requests.append(
                                {"url": req.url, "status": "failed", "failure": str(req.failure)}
                            ),
                        )

                        try:
                            resp = page.goto(url, wait_until="networkidle", timeout=args.timeout_ms)
                            status_code = resp.status if resp else None
                        except Exception as exc:
                            try:
                                resp = page.goto(url, wait_until="load", timeout=args.timeout_ms)
                                status_code = resp.status if resp else None
                            except Exception as exc2:
                                load_error = f"{exc} | fallback: {exc2}"

                        if args.wait_selector and not load_error:
                            try:
                                page.wait_for_selector(args.wait_selector, timeout=args.timeout_ms)
                            except Exception as exc:
                                load_error = f"wait_selector failed: {exc}"

                        if args.wait_ms > 0 and not load_error:
                            try:
                                page.wait_for_timeout(args.wait_ms)
                            except Exception as exc:
                                load_error = f"wait_ms failed: {exc}"

                        try:
                            page.screenshot(path=str(vp_png), full_page=False, timeout=args.timeout_ms)
                            vp_saved = str(vp_png)
                            page.screenshot(path=str(full_png), full_page=True, timeout=args.timeout_ms)
                            full_saved = str(full_png)
                        except Exception as exc:
                            load_error = f"{load_error + ' | ' if load_error else ''}screenshot failed: {exc}"

                        try:
                            probe = page.evaluate(DOM_PROBE_JS)
                        except Exception as exc:
                            probe = {"probe_error": str(exc)}
                    except Exception as exc:
                        load_error = f"capture failed: {exc}"
                    finally:
                        context.close()

                    record = {
                        "page": page_name,
                        "url": url,
                        "viewport": {"name": vp_name, "width": width, "height": height},
                        "status_code": status_code,
                        "load_error": load_error,
                        "viewport_screenshot": vp_saved,
                        "full_screenshot": full_saved,
                        "console_errors": console_errors[:20],
                        "page_errors": page_errors[:20],
                        "failed_requests": failed_requests[:20],
                        "probe": probe,
                    }
                    manifest["captures"].append(record)

                    s = manifest["summary"]
                    s["total_captures"] += 1
                    if load_error:
                        s["failed_captures"] += 1
                    s["total_console_errors"] += len(console_errors)
                    s["total_page_errors"] += len(page_errors)
                    s["total_failed_requests"] += len(failed_requests)
                    if probe.get("horizontalOverflowPx", 0) > 0:
                        s["captures_with_horizontal_overflow"] += 1
                    s["total_broken_images"] += int(probe.get("brokenImagesCount", 0))
                    s["total_zero_size_charts"] += int(probe.get("zeroSizeChartsCount", 0))
        finally:
            browser.close()

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(manifest_path), "summary": manifest["summary"]}, ensure_ascii=False))
    if manifest["summary"]["total_captures"] > 0 and manifest["summary"]["failed_captures"] == manifest["summary"]["total_captures"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
