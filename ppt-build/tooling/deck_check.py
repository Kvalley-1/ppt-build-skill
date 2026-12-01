#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
deck_check.py — 投影片自動檢查（取代「截圖一張一張用眼睛看」）

用法
    python3 deck_check.py <html>             # Step 5a：只檢查 HTML
    python3 deck_check.py <html> <pptx>      # Step 7a：PPTX 對照 HTML 檢查（含 qc.py 字級）

選項
    --selector .slide     指定投影片元素（預設自動找 16:9）
    --out DIR             圖片輸出資料夾（預設 系統暫存/deck_check/<檔名>/）。
                          指定時只會清掉上一次留下的檢查圖（html_NN／pptx_NN／issues_pNN／sheet_NN.png），
                          資料夾裡其他檔案不動；建議仍用專用的資料夾
    --sheet 6             拼板每張幾頁（預設 6）

檢查什麼（程式判斷，不靠眼睛）
    HTML：文字超出所在色塊/卡片、文字超出投影片、兩段文字互相壓到、捲軸式溢出（內容被裁掉）
    PPTX：頁數跟 HTML 一致、文字超出投影片、文字互相壓到、跟 HTML 版面差異大的頁、qc.py 字級字型

產出（agent 只需要看這些，不用逐頁看）
    · 終端機報告：每一頁 PASS／FAIL 與原因
    · issues_pNN.png：有問題的頁（HTML｜PPTX 左右並排，PPTX 模式才有右邊）
    · sheet_NN.png：6 頁一張拼板，給人看整體美感用（42 頁 = 7 張）

exit code：0 全部通過／1 有問題頁／2 參數或環境錯誤
"""
import argparse
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
QC_PY = os.path.join(os.path.dirname(HERE), "qc.py")
TILE_W, TILE_H = 640, 360
EDGE_T = 40            # 灰階落差多少算「輪廓」
SHIFT_R = 3            # 容許的位移（640 寬的圖上 3px ≈ 投影片上 6px）
DIFF_FAIL = 0.05       # 對不上的輪廓超過這個比例 → 挑出來給人看（實測一份 30 頁中文報告：正常頁 0–2.4%，有疊字的頁 9.1%）

HTML_JS = r"""
async (opts) => {
  if (opts.forceFont) {
    const st = document.createElement('style');
    st.textContent = `*:not(svg):not(svg *){font-family:"${opts.font}" !important;}`;
    document.head.appendChild(st);
  }
  const na = document.createElement('style');
  na.textContent = '*,*::before,*::after{animation:none!important;transition:none!important}';
  document.head.appendChild(na);
  try { await document.fonts.ready; } catch (e) {}
  let slides;
  if (opts.selector) slides = [...document.querySelectorAll(opts.selector)];
  else {
    const cand = [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.width >= 400 && r.height > 0 && Math.abs(r.width / r.height - 16/9) < 0.02; });
    slides = cand.filter(e => !cand.some(o => o !== e && o.contains(e)));
  }
  const cv = document.createElement('canvas').getContext('2d');
  const alpha = (c) => { if (!c || c === 'transparent') return 0; const m = c.match(/rgba?\(([^)]+)\)/); if (m) { const p = m[1].split(/[ ,\/]+/).filter(Boolean); return p.length > 3 ? parseFloat(p[3]) : 1; } return 1; };
  const range = document.createRange();
  const res = [];
  slides.forEach((slide, si) => {
    const sr = slide.getBoundingClientRect();
    const issues = [];
    const name = (e) => (e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '')).slice(0, 40);
    const snippet = (t) => t.replace(/\s+/g, ' ').trim().slice(0, 18);
    // 文字行框
    const blocks = [];
    const walker = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
    let tn;
    while ((tn = walker.nextNode())) {
      if (!/\S/.test(tn.data)) continue;
      const pe = tn.parentElement; const pcs = getComputedStyle(pe);
      if (pcs.visibility !== 'visible' || pcs.display === 'none' || parseFloat(pcs.opacity) === 0) continue;
      range.selectNodeContents(tn);
      const rects = [...range.getClientRects()].filter(r => r.width > 1 && r.height > 1);
      if (!rects.length) continue;
      blocks.push({ el: pe, rects, text: tn.data });
    }
    // ① 超出投影片
    for (const b of blocks) for (const r of b.rects) {
      if (r.right > sr.right + 2 || r.bottom > sr.bottom + 2 || r.left < sr.left - 2 || r.top < sr.top - 2) {
        issues.push(`文字超出投影片：「${snippet(b.text)}」`); break;
      }
    }
    // ② 超出所在色塊/卡片（最近一個有底色或框線的祖先）
    for (const b of blocks) {
      let box = null;
      for (let a = b.el; a && a !== slide; a = a.parentElement) {
        const cs = getComputedStyle(a);
        const bw = ['Top','Right','Bottom','Left'].reduce((s, k) => s + (parseFloat(cs['border'+k+'Width']) || 0), 0);
        if (alpha(cs.backgroundColor) > 0 || (cs.backgroundImage && cs.backgroundImage !== 'none') || bw > 0) { box = a; break; }
      }
      if (!box) continue;
      const q = box.getBoundingClientRect();
      if (b.rects.some(r => r.right > q.right + 2 || r.bottom > q.bottom + 2 || r.left < q.left - 2 || r.top < q.top - 2)) {
        issues.push(`文字超出框：「${snippet(b.text)}」超出 ${name(box)}`);
      }
    }
    // ③ 內容被裁掉（overflow hidden 且內容比框大）
    for (const e of slide.querySelectorAll('*')) {
      const cs = getComputedStyle(e);
      if (!/(hidden|clip|auto|scroll)/.test(cs.overflow + cs.overflowY + cs.overflowX)) continue;
      if (e.scrollHeight > e.clientHeight + 3 || e.scrollWidth > e.clientWidth + 3) {
        if (/\S/.test(e.textContent || '')) issues.push(`內容被裁掉：${name(e)}（內容高 ${e.scrollHeight}px ＞ 框高 ${e.clientHeight}px）`);
      }
    }
    // ④ 兩段文字互壓（不同元素的行框交疊）
    const lines = blocks.flatMap(b => b.rects.map(r => ({ r, b })));
    outer: for (let i = 0; i < lines.length; i++) for (let j = i + 1; j < lines.length; j++) {
      const A = lines[i], B = lines[j];
      if (A.b.el === B.b.el || A.b.el.contains(B.b.el) || B.b.el.contains(A.b.el)) continue;
      const w = Math.min(A.r.right, B.r.right) - Math.max(A.r.left, B.r.left);
      const h = Math.min(A.r.bottom, B.r.bottom) - Math.max(A.r.top, B.r.top);
      if (w <= 2 || h <= 2) continue;
      const small = Math.min(A.r.width * A.r.height, B.r.width * B.r.height);
      if (w * h > small * 0.25) { issues.push(`文字互壓：「${snippet(A.b.text)}」與「${snippet(B.b.text)}」`); break outer; }
    }
    res.push({ index: si + 1, rect: { x: sr.left + scrollX, y: sr.top + scrollY, width: sr.width, height: sr.height }, issues: [...new Set(issues)] });
  });
  return res;
}
"""


def load_qc():
    spec = importlib.util.spec_from_file_location("ppt_qc", QC_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def render_html(html, selector, outdir, force_font, font):
    from playwright.sync_api import sync_playwright
    shots = []
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1).new_page()
        page.goto("file://" + html)
        page.wait_for_load_state("load")
        page.wait_for_timeout(400)
        info = page.evaluate(HTML_JS, {"selector": selector, "forceFont": force_font, "font": font})
        for s in info:
            path = os.path.join(outdir, "html_%02d.png" % s["index"])
            page.screenshot(path=path, clip=s["rect"], full_page=True)
            shots.append(path)
        browser.close()
    return info, shots


def _pptx_to_pdf_like_powerpoint(pptx, workdir):
    """LibreOffice 預設會在「中文緊鄰英數字」之間自動插空隙（PowerPoint 沒有這個行為），
    整行會變寬、表格會多折行，檢查就會誤報。做法：先轉成 ODP，把 text-autospace 關掉，再轉 PDF。
    實測：關掉後純中文／純英數／中英交錯／全形標點寬度都跟 Chrome 差 0.1% 以內。"""
    import re
    import zipfile
    subprocess.run(["soffice", "--headless", "--convert-to", "odp", "--outdir", workdir, pptx],
                   capture_output=True, text=True, timeout=600)
    odps = [f for f in os.listdir(workdir) if f.lower().endswith(".odp")]
    if not odps:
        return None
    src = os.path.join(workdir, odps[0])
    dst = os.path.join(workdir, "noautospace.odp")
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename in ("styles.xml", "content.xml"):
                s = data.decode("utf-8")
                s = s.replace('text-autospace="ideograph-alpha"', 'text-autospace="none"')
                if info.filename == "styles.xml" and 'text-autospace="none"' not in s:
                    s = re.sub(r"<style:paragraph-properties(?![^>]*text-autospace)",
                               '<style:paragraph-properties style:text-autospace="none"', s)
                data = s.encode("utf-8")
            comp = zipfile.ZIP_STORED if info.filename == "mimetype" else zipfile.ZIP_DEFLATED
            zout.writestr(info, data, compress_type=comp)
    os.remove(src)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", workdir, dst],
                   capture_output=True, text=True, timeout=600)
    pdf = os.path.join(workdir, "noautospace.pdf")
    return pdf if os.path.exists(pdf) else None


def render_pptx(pptx, outdir):
    import fitz
    pdfdir = tempfile.mkdtemp(prefix="deckchk_pdf_")
    pdf = _pptx_to_pdf_like_powerpoint(pptx, pdfdir)
    if not pdf:
        r = subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", pdfdir, pptx],
                           capture_output=True, text=True, timeout=600)
        pdfs = [f for f in os.listdir(pdfdir) if f.lower().endswith(".pdf")]
        if not pdfs:
            raise RuntimeError("LibreOffice 轉 PDF 失敗：%s %s" % (r.stdout, r.stderr))
        pdf = os.path.join(pdfdir, pdfs[0])
        print("⚠ 無法關閉 LibreOffice 中英自動空隙，中英混排的行可能被誤報為變寬")
    doc = fitz.open(pdf)
    shots, text_issues = [], []
    for i, pg in enumerate(doc):
        zoom = TILE_W * 2 / pg.rect.width
        pix = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        path = os.path.join(outdir, "pptx_%02d.png" % (i + 1))
        pix.save(path)
        shots.append(path)
        # 文字：超出投影片、互壓
        W, H = pg.rect.width, pg.rect.height
        spans = []
        for blk in pg.get_text("dict")["blocks"]:
            for ln in blk.get("lines", []):
                txt = "".join(s["text"] for s in ln["spans"]).strip()
                if not txt:
                    continue
                spans.append((fitz.Rect(ln["bbox"]), txt, len(spans)))
        issues = []
        for rect, txt, _ in spans:
            if rect.x1 > W + 2 or rect.y1 > H + 2 or rect.x0 < -2 or rect.y0 < -2:
                issues.append("文字超出投影片：「%s」" % txt[:18])
        found = False
        for a in range(len(spans)):
            if found:
                break
            ra, ta, ba = spans[a]
            for b in range(a + 1, len(spans)):
                rb, tb, bb = spans[b]
                if ba == bb:
                    continue
                inter = ra & rb
                if inter.is_empty or inter.width <= 1.5 or inter.height <= 1.5:
                    continue
                small = min(ra.width * ra.height, rb.width * rb.height)
                if small > 0 and inter.width * inter.height > small * 0.3:
                    issues.append("文字互壓：「%s」與「%s」" % (ta[:18], tb[:18]))
                    found = True
                    break
        text_issues.append(sorted(set(issues)))
    shutil.rmtree(pdfdir, ignore_errors=True)
    return shots, text_issues


def _edges(path):
    from PIL import Image
    import numpy as np
    a = np.asarray(Image.open(path).convert("L").resize((TILE_W, TILE_H), Image.BOX), dtype=np.int16)
    gx = np.zeros_like(a)
    gy = np.zeros_like(a)
    gx[:, 1:] = np.abs(a[:, 1:] - a[:, :-1])
    gy[1:, :] = np.abs(a[1:, :] - a[:-1, :])
    return np.maximum(gx, gy) > EDGE_T


def _dilate(m, r):
    import numpy as np
    out = m.copy()
    for d in range(1, r + 1):
        out[:, d:] |= m[:, :-d]
        out[:, :-d] |= m[:, d:]
    m2 = out.copy()
    for d in range(1, r + 1):
        out[d:, :] |= m2[:-d, :]
        out[:-d, :] |= m2[d:, :]
    return out


def diff_score(a_path, b_path):
    """比「輪廓」不比像素：兩邊的字與框線輪廓，容許 SHIFT_R px 內的小位移（字體反鋸齒、1–2px 偏移不算）。
    分數 = 對不上的輪廓 ÷ 全部輪廓。字多折一行、爆框、少一塊、位置跑掉 → 分數明顯升高。"""
    ea, eb = _edges(a_path), _edges(b_path)
    miss = (ea & ~_dilate(eb, SHIFT_R)) | (eb & ~_dilate(ea, SHIFT_R))
    total = max(1, int(ea.sum() + eb.sum()))
    return float(miss.sum()) * 2 / total, miss


def side_by_side(paths, labels, out, heat=None):
    from PIL import Image, ImageDraw
    import numpy as np
    tiles = []
    for p in paths:
        im = Image.open(p).convert("RGB").resize((TILE_W, TILE_H), Image.LANCZOS)
        tiles.append(im)
    if heat is not None:
        base = tiles[-1].copy()
        mask = Image.fromarray(_dilate(heat, 1).astype("uint8") * 255).resize((TILE_W, TILE_H), Image.NEAREST)
        red = Image.new("RGB", (TILE_W, TILE_H), (230, 40, 40))
        base.paste(red, (0, 0), mask.point(lambda v: 150 if v else 0))
        tiles.append(base)
        labels = labels + ["差異處（紅）"]
    sheet = Image.new("RGB", (TILE_W * len(tiles) + 10 * (len(tiles) - 1), TILE_H + 34), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    for i, (t, lb) in enumerate(zip(tiles, labels)):
        x = i * (TILE_W + 10)
        sheet.paste(t, (x, 34))
        dr.text((x + 6, 8), lb, fill=(20, 40, 70), font=_font(18))
    sheet.save(out)


_FONTS = {}


def _font(size):
    from PIL import ImageFont
    if size in _FONTS:
        return _FONTS[size]
    for cand in ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Medium.ttc",
                 "/Library/Fonts/Arial Unicode.ttf"):
        if os.path.exists(cand):
            try:
                _FONTS[size] = ImageFont.truetype(cand, size)
                return _FONTS[size]
            except Exception:
                pass
    _FONTS[size] = ImageFont.load_default()
    return _FONTS[size]


def contact_sheets(paths, outdir, per, prefix, flagged):
    from PIL import Image, ImageDraw
    cols = 3 if per > 4 else 2
    rows = (per + cols - 1) // cols
    tw, th = 560, 315
    out = []
    for n in range(0, len(paths), per):
        chunk = paths[n:n + per]
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * 12, rows * (th + 30) + 12), (238, 238, 238))
        dr = ImageDraw.Draw(sheet)
        for i, p in enumerate(chunk):
            r, c = divmod(i, cols)
            x, y = 12 + c * (tw + 12), 12 + r * (th + 30)
            im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
            sheet.paste(im, (x, y + 26))
            no = n + i + 1
            mark = "  ⚠" if no in flagged else ""
            dr.text((x, y + 2), "P%02d%s" % (no, mark), fill=(200, 30, 30) if mark else (30, 30, 30), font=_font(20))
        path = os.path.join(outdir, "%s_%02d.png" % (prefix, n // per + 1))
        sheet.save(path)
        out.append(path)
    return out


def main(argv):
    ap = argparse.ArgumentParser(description="投影片自動檢查（HTML／PPTX）")
    ap.add_argument("html")
    ap.add_argument("pptx", nargs="?")
    ap.add_argument("--selector")
    ap.add_argument("--out")
    ap.add_argument("--sheet", type=int, default=6)
    ap.add_argument("--no-force-font", action="store_true")
    ap.add_argument("--font", default="Microsoft YaHei UI")
    a = ap.parse_args(argv[1:])

    html = os.path.abspath(os.path.expanduser(a.html))
    pptx = os.path.abspath(os.path.expanduser(a.pptx)) if a.pptx else None
    for p in (html, pptx):
        if p and not os.path.isfile(p):
            print("找不到檔案：%s" % p)
            return 2
    base = os.path.splitext(os.path.basename(pptx or html))[0]
    if a.out:
        # 使用者指定的資料夾：只清掉 deck_check 自己上一次產的圖，不動其他檔案
        outdir = os.path.abspath(os.path.expanduser(a.out))
        os.makedirs(outdir, exist_ok=True)
        own = re.compile(r"(html|pptx)_\d+\.png|issues_p\d+\.png|sheet_\d+\.png")
        for f in os.listdir(outdir):
            fp = os.path.join(outdir, f)
            if own.fullmatch(f) and os.path.isfile(fp):
                os.remove(fp)
    else:
        outdir = os.path.join(tempfile.gettempdir(), "deck_check", base)
        shutil.rmtree(outdir, ignore_errors=True)
        os.makedirs(outdir, exist_ok=True)

    info, html_shots = render_html(html, a.selector, outdir, not a.no_force_font, a.font)
    n = len(info)
    report = {s["index"]: {"html": s["issues"], "pptx": [], "diff": None} for s in info}
    fatal = []

    pptx_shots = []
    qc_violations = []
    if not pptx:
        # HTML 階段就檢查字級字型——不合規的 HTML 轉成 PPT 一定過不了 qc，等到 PPT 階段才發現就要整份重排
        try:
            qc_violations = load_qc().qc_html(html, verbose=False)
        except Exception as e:
            qc_violations = ["qc.py HTML 檢查無法執行：%s" % e]
    if pptx:
        pptx_shots, pptx_text = render_pptx(pptx, outdir)
        if len(pptx_shots) != n:
            fatal.append("頁數不一致：HTML %d 頁、PPTX %d 頁" % (n, len(pptx_shots)))
        for i in range(min(n, len(pptx_shots))):
            idx = i + 1
            score, heat = diff_score(html_shots[i], pptx_shots[i])
            report[idx]["diff"] = score
            report[idx]["pptx"] = list(pptx_text[i])
            report[idx]["_heat"] = heat
            if score > DIFF_FAIL:
                report[idx]["pptx"].append("跟 HTML 版面差異 %.1f%%（紅色是差異處）" % (score * 100))
        try:
            qc = load_qc()
            qc_violations = qc.qc_pptx(pptx, verbose=False)
        except SystemExit as e:
            qc_violations = ["qc.py 無法執行：%s" % e]

    flagged = []
    for idx in sorted(report):
        rp = report[idx]
        # HTML 模式：HTML 自己的問題要擋；PPTX 模式：HTML 已經在 Step 5a 審過，只看 PPTX 有沒有走樣
        probs = rp["pptx"] if pptx else rp["html"]
        if probs:
            flagged.append(idx)
            paths, labels = [html_shots[idx - 1]], ["HTML P%02d" % idx]
            if pptx and idx - 1 < len(pptx_shots):
                paths.append(pptx_shots[idx - 1])
                labels.append("PPTX P%02d" % idx)
            side_by_side(paths, labels, os.path.join(outdir, "issues_p%02d.png" % idx),
                         heat=rp.get("_heat") if pptx and rp["diff"] and rp["diff"] > DIFF_FAIL else None)

    sheets = contact_sheets(pptx_shots or html_shots, outdir, a.sheet, "sheet", set(flagged))

    # ── 報告 ──
    mode = "PPTX 對照 HTML（Step 7a）" if pptx else "HTML（Step 5a）"
    print("══ deck_check ─ %s ─ %s" % (mode, os.path.basename(pptx or html)))
    for f in fatal:
        print("❌ " + f)
    for idx in sorted(report):
        rp = report[idx]
        probs = rp["pptx"] if pptx else rp["html"]
        d = "" if rp["diff"] is None else "  差異 %.1f%%" % (rp["diff"] * 100)
        if probs:
            print("❌ P%02d%s" % (idx, d))
            for pr in probs:
                print("     · " + pr)
        else:
            print("✓ P%02d%s" % (idx, d))
    if qc_violations:
        print("❌ qc.py 字級／字型：%d 項" % len(qc_violations))
        for v in qc_violations[:30]:
            print("     · " + v.replace("\n", " "))
        if len(qc_violations) > 30:
            print("     …另有 %d 項（完整清單：python3 %s %s）" % (len(qc_violations) - 30, QC_PY, pptx or html))
    else:
        print("✓ qc.py 字級／字型 0 violations")
    print()
    print("要看的圖（不用逐頁看）：")
    if flagged:
        print("  1. 有問題的頁：%s" % "、".join("issues_p%02d.png" % i for i in flagged))
    print("  %s. 整體美感拼板（%d 頁一張）：%s" % ("2" if flagged else "1", a.sheet, "、".join(os.path.basename(s) for s in sheets)))
    print("  資料夾：%s" % outdir)

    bad = bool(flagged or fatal or qc_violations)
    print()
    print("❌ 有問題，修完再跑一次" if bad else "✓ 全部通過")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
