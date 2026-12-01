#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
html2pptx.py — 已審過的 HTML 投影片 → 可編輯 PPTX（ppt-build Step 7 唯一做法）

用法
    python3 html2pptx.py <已審過的.html> <輸出.pptx> [選項]

選項
    --selector .slide     指定投影片元素（預設自動找 16:9 的元素）
    --pages 1-5,8         只轉這幾頁（除錯用）
    --no-force-font       量座標時不強制換成 Microsoft YaHei UI（預設會換，PPT 才會跟量到的一致）
    --viewport 1920x1080  開 HTML 的視窗大小
    --keep-json           保留中間資料 <輸出>.deck.json（除錯用）

做了什麼
    1. 用 Chrome 打開 HTML，讀出每個框、每一行字的真實位置（html2pptx_extract.js）
    2. 漸層／SVG／旋轉這類 PPT 做不出來的裝飾，只把裝飾截成透明圖（字不截，字一律可編輯）
    3. 交給 pptxgenjs 照座標寫成 .pptx（html2pptx_build.js）
    不需要、也不准再手寫任何轉換程式。

安全
    · 輸出檔已存在 → 直接拒絕（已存在的 .pptx 可能已經被人手動改過，是活文件）。
      只有使用者明確要求「重新產生、覆蓋舊檔」時，才在指令前加 REGEN=1。

依賴：playwright（Chrome）、node + pptxgenjs。實測可用。
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
EXTRACT_JS = os.path.join(HERE, "html2pptx_extract.js")
BUILD_JS = os.path.join(HERE, "html2pptx_build.js")

RASTER_ON = """(a) => {
  let st = document.getElementById('__h2p_r');
  if (!st) { st = document.createElement('style'); st.id = '__h2p_r'; document.head.appendChild(st); }
  const sel = `[data-h2p-id="${a.id}"]`;
  const base = 'html,body{background:transparent!important;background-image:none!important}body *{visibility:hidden!important}';
  st.textContent = a.mode === 'all'
    ? base + `${sel},${sel} *{visibility:visible!important}`
    : base + `${sel}{visibility:visible!important;color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important}`;
  return new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(true))));
}"""
RASTER_OFF = """() => { const st = document.getElementById('__h2p_r'); if (st) st.textContent = ''; return true; }"""


def parse_pages(spec):
    if not spec:
        return []
    out = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def find_node():
    for cand in ("node", "/opt/homebrew/bin/node", "/usr/local/bin/node"):
        try:
            subprocess.run([cand, "--version"], capture_output=True, check=True)
            return cand
        except Exception:
            continue
    sys.exit("找不到 node")


def main(argv):
    ap = argparse.ArgumentParser(description="已審過的 HTML 投影片 → 可編輯 PPTX")
    ap.add_argument("html")
    ap.add_argument("pptx")
    ap.add_argument("--selector")
    ap.add_argument("--pages")
    ap.add_argument("--no-force-font", action="store_true")
    ap.add_argument("--viewport", default="1920x1080")
    ap.add_argument("--keep-json", action="store_true")
    ap.add_argument("--font", default="Microsoft YaHei UI")
    a = ap.parse_args(argv[1:])

    html = os.path.abspath(os.path.expanduser(a.html))
    out = os.path.abspath(os.path.expanduser(a.pptx))
    if not os.path.isfile(html):
        sys.exit("找不到 HTML：%s" % html)
    if not out.lower().endswith(".pptx"):
        sys.exit("輸出檔要是 .pptx")
    if os.path.exists(out) and os.environ.get("REGEN") != "1":
        sys.exit("🔴 輸出檔已存在，拒絕覆蓋：%s\n   已存在的 .pptx 可能已經被人手動改過。換一個新檔名；"
                 "只有使用者明確要求重新產生、覆蓋舊檔，才能在指令前加 REGEN=1。" % out)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("需要 playwright：pip install playwright")

    vw, vh = [int(v) for v in a.viewport.lower().split("x")]
    t0 = time.time()
    with open(EXTRACT_JS, encoding="utf-8") as f:
        extract_src = f.read()

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=2)
        page = ctx.new_page()
        page.goto("file://" + html)
        page.wait_for_load_state("load")
        page.wait_for_timeout(500)
        deck = page.evaluate(extract_src, {
            "selector": a.selector, "only": parse_pages(a.pages),
            "forceFont": not a.no_force_font, "fontFace": a.font,
        })
        if not deck or deck.get("error"):
            browser.close()
            sys.exit("量測失敗：%s" % (deck or {}).get("error"))
        t_measure = time.time() - t0

        # 裝飾截圖（透明 PNG；滿版照片用 JPEG）
        jobs = []
        for sd in deck["slides"]:
            if sd.get("background") and sd["background"].get("clip"):
                jobs.append(sd["background"])
            jobs += [it for it in sd["items"] if it["t"] == "raster"]
        for job in jobs:
            page.evaluate(RASTER_ON, {"id": job["id"], "mode": job["mode"]})
            c = job["clip"]
            clip = {"x": c["x"], "y": c["y"], "width": max(1, c["width"]), "height": max(1, c["height"])}
            # 大面積裝飾（漸層底圖等，超過投影片 40%）用 1 倍解析度就夠，2 倍會讓檔案暴增（實測一份 30 頁 21MB）
            big = (job["w"] * job["h"]) > 0.4 * 13.333 * 7.5 and not job.get("jpeg")
            scale = "css" if big else "device"
            if job.get("jpeg"):
                buf = page.screenshot(clip=clip, full_page=True, type="jpeg", quality=88)
                job["data"] = "image/jpeg;base64," + base64.b64encode(buf).decode()
            else:
                buf = page.screenshot(clip=clip, full_page=True, omit_background=True, type="png", scale=scale)
                job["data"] = "image/png;base64," + base64.b64encode(buf).decode()
            job.pop("clip", None)
        page.evaluate(RASTER_OFF)
        browser.close()
    t_raster = time.time() - t0 - t_measure

    for sd in deck["slides"]:
        bg = sd.get("background")
        if bg and bg.get("data"):
            sd["background"] = {"data": bg["data"]}

    tmpdir = tempfile.mkdtemp(prefix="h2p_")
    jpath = os.path.join(tmpdir, "deck.json")
    with open(jpath, "w", encoding="utf-8") as f:
        json.dump(deck, f, ensure_ascii=False)

    env = dict(os.environ)
    env["NODE_PATH"] = env.get("NODE_PATH", "") + os.pathsep + "/opt/homebrew/lib/node_modules"
    r = subprocess.run([find_node(), BUILD_JS, jpath, out], capture_output=True, text=True, env=env)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr)
        sys.exit("寫出 PPTX 失敗（中間資料留在 %s）" % jpath)
    stats = json.loads(r.stdout.strip().splitlines()[-1])
    if a.keep_json:
        keep = out[:-5] + ".deck.json"
        os.replace(jpath, keep)
        print("中間資料：%s" % keep)

    total = time.time() - t0
    print("✓ %s" % out)
    print("  %d 頁｜文字框 %d｜色塊/線 %d｜表格 %d｜圖片 %d｜裝飾截圖 %d"
          % (stats["slides"], stats["texts"], stats["shapes"], stats["tables"], stats["images"], stats["rasters"]))
    print("  耗時 %.1f 秒（量測 %.1f／截圖 %.1f／寫檔 %.1f）"
          % (total, t_measure, t_raster, total - t_measure - t_raster))
    warns = deck.get("warnings") or []
    if warns:
        print("  ⚠ %d 則提醒：" % len(warns))
        for w in dict.fromkeys(warns):
            print("    · " + w)
    print("  下一步：python3 %s <html> %s" % (os.path.join(HERE, "deck_check.py"), out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
