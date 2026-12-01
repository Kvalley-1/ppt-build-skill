#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
qc.py — ppt-build 品管腳本（HTML 預覽 + PPTX 產出）

用法
    python3 qc.py <html路徑> [pptx路徑]
    python3 qc.py <pptx路徑>              # 只檢查 PPTX 也可以（依副檔名判斷，順序不拘）

exit code
    0 = 全部通過
    1 = 有 violation（流程必須擋下來，不得回報「完成」）
    2 = 參數 / 檔案 / 依賴問題

依賴
    - HTML 檢查：純標準庫，零依賴
    - PPTX 檢查：python-pptx
        安裝：pip3 install python-pptx
        確認：python3 -c "import pptx; print(pptx.__version__)"
      （實測 python-pptx 1.0.2 / Python 3.12 可用）

規則正本
    chinese-font.md（字型與字級）、logo-sop.md（logo 硬鎖）、workflow.md（Step 7 / Step 8）
    本檔是那些規則的「可執行版本」——規則編進程式碼，不靠記憶遵守。
"""

import os
import re
import sys
from bisect import bisect_right

# ── FONT CONSTANTS（正本見 chinese-font.md，只准改這裡）─────────────────
TITLE_MIN = 32          # 內頁標題最小 32pt（目標 36pt）
CONTENT_MIN = 18        # 內文 / 條列最小 18pt（目標 20pt）
TABLE_MIN = 14          # 表格 cell 最小 14pt
ALLOWED_CN_FONTS = {"Microsoft YaHei UI", "Microsoft YaHei UI Light"}   # 中文字體強制指定（Light＝同一套字的細體）

# 16:9 投影片 = 13.333in x 7.5in = 960pt x 540pt
SLIDE_PT_WIDTH = 960.0
DEFAULT_SLIDE_PX_WIDTH = 1200.0             # 找不到宣告時的假設值（= 1.25 px/pt）

# 豁免：只有這些字樣才跳過字級檢查（裝飾性元素）
EXEMPT_TOKENS = ("badge", "pgnum", "pnum", "pagenum", "footnote")

# 判定「這是標題」的 shape 名稱樣式
TITLE_NAME_RE = re.compile(r"title|heading|hdr|標題", re.I)
# 字級分群推斷標題時，最小要多大才算「這頁的標題」
TITLE_CLUSTER_HINT = 24

CJK_RE = re.compile(r"[㐀-䶿一-鿿豈-﫿　-〿＀-￯]")

BOLD = "\033[1m" if sys.stdout.isatty() else ""
RED = "\033[31m" if sys.stdout.isatty() else ""
YEL = "\033[33m" if sys.stdout.isatty() else ""
GRN = "\033[32m" if sys.stdout.isatty() else ""
DIM = "\033[2m" if sys.stdout.isatty() else ""
OFF = "\033[0m" if sys.stdout.isatty() else ""


def _is_exempt(name: str) -> bool:
    """正規化後比對豁免字樣 — 讓 .pg-num / pg_num / Page Num 都能對上 pgnum。"""
    low = re.sub(r"[^a-z0-9]", "", (name or "").lower())
    return any(tok in low for tok in EXEMPT_TOKENS)


TABLE_CTX_RE = re.compile(r"^(?:td|th)(?:[.:\s]|$)|^<(?:td|th)\b", re.I)


def _is_table_cell_ctx(ctx: str) -> bool:
    """HTML 階段判斷這個 font-size 是不是表格 cell（td/th），跟 qc_pptx() 的
    table_min/"表格 cell" 判準對齊，避免表格內文字被錯套 CONTENT_MIN(18pt)。"""
    return bool(TABLE_CTX_RE.match((ctx or "").strip()))


# ══════════════════════════════════════════════════════════════════════
#  HTML QC
# ══════════════════════════════════════════════════════════════════════

FONT_SIZE_RE = re.compile(r"font-size\s*:\s*([^;{}]+)", re.I)
CSS_VAR_DECL_RE = re.compile(r"(--[\w-]+)\s*:\s*([^;{}]+)")
LEN_RE = re.compile(r"^([0-9]*\.?[0-9]+)\s*(px|pt|vw|vh|rem|em|%)?$", re.I)
NUM_RE = re.compile(r"^[0-9]*\.?[0-9]+$")
PX_PER_PT_RE = re.compile(r"--px-per-pt\s*:\s*([0-9]*\.?[0-9]+)")
PT_VAR_RE = re.compile(r"--pt\s*:\s*([0-9]*\.?[0-9]+)px")
SLIDE_VAR_W_RE = re.compile(r"--slide-w\s*:\s*([0-9]*\.?[0-9]+)px")
SLIDE_VAR_H_RE = re.compile(r"--slide-h\s*:\s*([0-9]*\.?[0-9]+)px")
SLIDE_W_RE = re.compile(r"\.(?:slide|page)[^{}]{0,80}\{[^{}]*?(?<!-)\bwidth\s*:\s*"
                        r"(?:min\(|max\(|clamp\()?\s*([0-9]*\.?[0-9]+)px", re.S | re.I)
SLIDE_H_RE = re.compile(r"\.(?:slide|page)[^{}]{0,80}\{[^{}]*?(?<!-)\bheight\s*:\s*"
                        r"(?:min\(|max\(|clamp\()?\s*([0-9]*\.?[0-9]+)px", re.S | re.I)
# ⚠ 舊版 `[^-]width` 要求「width」前一定要有一個非連字號字元，導致 `.slide{width:1600px...}`
# 這種 width 是區塊第一個屬性、前面緊接 `{` 沒有任何字元的寫法完全比對不到，
# 靜默 fallback 回預設 1200px 假設值，讓整份 QC 用錯 scale（實際案例踩過）。
# 改用 (?<!-)\bwidth 後：`{width:...}`（緊接大括號）可比對，`border-width:...` 仍正確排除。
# A4 直式模板用 aspect-ratio:210/297 定版面，沒有寫死 height
ASPECT_RE = re.compile(r"aspect-ratio\s*:\s*([0-9]*\.?[0-9]+)\s*/\s*([0-9]*\.?[0-9]+)")

# 版面 → 實際 pt 寬（不是每套模板都是 16:9，A4 直式提案書也走這支腳本）
CANVASES = [
    (16 / 9.0, 960.0, "16:9"),
    (4 / 3.0, 720.0, "4:3"),
    (1 / 1.41421, 595.28, "A4 直式"),
    (1.41421, 841.89, "A4 橫式"),
]
SLIDE_MARK_RE = re.compile(r"class\s*=\s*[\"'][^\"']*\bslide\b", re.I)


def _line_of(src: str, pos: int) -> int:
    return src.count("\n", 0, pos) + 1


# ── CSS 數值解析 ──────────────────────────────────────────────────────
# 模板正在從裸 px 改成 font-size:var(--fs-body) / calc(18*var(--pt))。
# 不解析這些寫法的話，整份 QC 會因為「算不出來」而全部放行 = 假通過。

def _split_top(expr, sep):
    """依巢狀深度為 0 的分隔字元切開（括號內的 sep 不切）。"""
    out, depth, cur = [], 0, ""
    for ch in expr:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == sep and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def _css_vars(src):
    """收集所有 custom property 宣告（後面的覆蓋前面的，media query 不細分）。"""
    return {m.group(1): m.group(2).strip() for m in CSS_VAR_DECL_RE.finditer(src)}


def _resolve_len(expr, cssvars, slide_px, px_per_pt, depth=0):
    """把 CSS 長度算成 px。回傳 (px, 展開說明)；靜態算不出來回 (None, None)。"""
    e = re.sub(r"!important", "", (expr or "")).strip().rstrip(";").strip()
    if not e or depth > 8:
        return None, None

    m = LEN_RE.match(e)
    if m:
        v, u = float(m.group(1)), (m.group(2) or "").lower()
        if u == "px":
            return v, e
        if u == "pt":
            return v * px_per_pt, e
        if u == "vw":                      # 預覽視窗寬 ≈ 投影片寬
            return v * slide_px / 100.0, e
        return None, None                  # rem/em/%/無單位 → 不猜，交給人工

    m = re.match(r"^var\(\s*(--[\w-]+)\s*(?:,\s*(.+))?\)$", e, re.S)
    if m:
        name, fallback = m.group(1), m.group(2)
        if name in cssvars:
            px, shown = _resolve_len(cssvars[name], cssvars, slide_px, px_per_pt, depth + 1)
            if px is not None:
                return px, "%s → %s" % (e, shown)
        if fallback:
            return _resolve_len(fallback, cssvars, slide_px, px_per_pt, depth + 1)
        return None, None

    m = re.match(r"^calc\((.+)\)$", e, re.S | re.I)
    if m:
        inner = m.group(1)
        for sep, op in (("*", "mul"), ("/", "div")):
            parts = _split_top(inner, sep)
            if len(parts) != 2:
                continue
            a, b = parts[0].strip(), parts[1].strip()
            av = float(a) if NUM_RE.match(a) else None
            bv = float(b) if NUM_RE.match(b) else None
            apx = _resolve_len(a, cssvars, slide_px, px_per_pt, depth + 1)[0] if av is None else None
            bpx = _resolve_len(b, cssvars, slide_px, px_per_pt, depth + 1)[0] if bv is None else None
            if op == "mul":
                if av is not None and bpx is not None:
                    return av * bpx, "%s → %.1fpx" % (e, av * bpx)
                if bv is not None and apx is not None:
                    return apx * bv, "%s → %.1fpx" % (e, apx * bv)
            elif op == "div" and apx is not None and bv:
                return apx / bv, "%s → %.1fpx" % (e, apx / bv)
        return None, None

    m = re.match(r"^clamp\((.+)\)$", e, re.S | re.I)
    if m:
        args = [a.strip() for a in _split_top(m.group(1), ",")]
        if len(args) == 3:
            lo, pref, hi = [_resolve_len(a, cssvars, slide_px, px_per_pt, depth + 1)[0]
                            for a in args]
            val = pref if pref is not None else lo
            if val is not None:
                if lo is not None:
                    val = max(val, lo)
                if hi is not None:
                    val = min(val, hi)
                return val, "%s → %.1fpx" % (e, val)
        return None, None

    return None, None


def _context_for(src: str, pos: int) -> str:
    """回推這個 font-size 屬於哪個 CSS selector 或哪個 inline 標籤。"""
    lt = src.rfind("<", 0, pos)
    gt = src.rfind(">", 0, pos)
    if lt > gt:                                    # 在 tag 內 → inline style
        end = src.find(">", pos)
        tag = src[lt:end + 1 if end != -1 else pos + 60]
        name = re.match(r"<\s*([a-zA-Z][\w-]*)", tag)
        cls = re.search(r"class\s*=\s*[\"']([^\"']*)[\"']", tag)
        idd = re.search(r"id\s*=\s*[\"']([^\"']*)[\"']", tag)
        parts = ["<%s>" % (name.group(1) if name else "?")]
        if idd:
            parts.append("#" + idd.group(1))
        if cls:
            parts.append("." + ".".join(cls.group(1).split()))
        return " ".join(parts) + "  [inline style]"

    brace = src.rfind("{", 0, pos)                 # 在 CSS rule 內
    if brace == -1:
        return "(unknown)"
    start = max(src.rfind("}", 0, brace), src.rfind("{", 0, brace),
                src.rfind(";", 0, brace), src.rfind("<style", 0, brace))
    sel = re.sub(r"/\*.*?\*/", " ", src[start + 1:brace], flags=re.S)
    sel = re.sub(r"\s+", " ", sel).strip().lstrip(">").strip()
    return (sel[-90:] if len(sel) > 90 else sel) or "(unknown)"


def _resolve_px_per_pt(src: str):
    """回傳 (px_per_pt, 說明字串)。

    ⚠ 為什麼要交叉驗證：曾有模板宣告 `--px-per-pt: 0.75`，但它自己的註解
    寫「1px 換算成幾 pt」——那是 pt-per-px，名字剛好取反。直接照字面用會把 12px 算成
    16pt（實際是 9pt），整份 QC 形同虛設。所以 .slide 實際寬度是 ground truth，
    宣告值只拿來對帳；對不上就以寬度為準並警告。
    """
    declared = None
    m = PX_PER_PT_RE.search(src)
    if m and float(m.group(1)) > 0:
        declared = float(m.group(1))

    width = height = None
    for rx in (SLIDE_VAR_W_RE, SLIDE_W_RE):
        m = rx.search(src)
        if m and float(m.group(1)) > 0:
            width = float(m.group(1))
            break
    for rx in (SLIDE_VAR_H_RE, SLIDE_H_RE):
        m = rx.search(src)
        if m and float(m.group(1)) > 0:
            height = float(m.group(1))
            break

    if width:
        ratio = None
        if height:
            ratio = width / height
        else:
            m = ASPECT_RE.search(src)
            if m and float(m.group(2)):
                ratio = float(m.group(1)) / float(m.group(2))
        pt_w, canvas = SLIDE_PT_WIDTH, "16:9"
        if ratio:
            best = min(CANVASES, key=lambda c: abs(ratio - c[0]) / c[0])
            if abs(ratio - best[0]) / best[0] <= 0.03:
                pt_w, canvas = best[1], best[2]
        expected = width / pt_w
        base = "版面 %s，%gpx ÷ %gpt" % (canvas, width, pt_w)

        if declared is None:
            m = PT_VAR_RE.search(src)
            if m and abs(float(m.group(1)) - expected) / expected <= 0.05:
                return expected, base + "（與 --pt: %spx 宣告一致）" % m.group(1)
            return expected, "找不到 --px-per-pt 宣告，改用 " + base

        # ⚠ px-per-pt 接近 1.0 時，正讀與倒讀都會落在 5% 內 → 必須挑誤差小的那個，
        #    不能「先命中先贏」。creative-brief-agency 宣告 1.0213（實際是倒數）就是這個坑。
        err_direct = abs(declared - expected) / expected
        err_invert = abs(1.0 / declared - expected) / expected if declared else 9e9
        if min(err_direct, err_invert) > 0.05:
            return expected, ("⚠ 宣告 --px-per-pt: %g 與 %s 推得的 %.4f 不符，採用寬度推算值"
                              % (declared, base, expected))
        if err_direct <= err_invert:
            return declared, "宣告 --px-per-pt: %g（與 %s 相符）" % (declared, base)
        return expected, ("⚠ 宣告 --px-per-pt: %g 實為 pt-per-px（倒數），已依 %s 校正為 %.4f"
                          % (declared, base, expected))

    if declared is not None:
        if declared < 1.0:      # 16:9 投影片的 px-per-pt 不可能 <1，這是被寫成倒數了
            return 1.0 / declared, ("⚠ 宣告 --px-per-pt: %g <1，判定為 pt-per-px（倒數），"
                                    "取倒數 %.4f" % (declared, 1.0 / declared))
        return declared, "檔案宣告 --px-per-pt: %g" % declared

    return (DEFAULT_SLIDE_PX_WIDTH / SLIDE_PT_WIDTH,
            "找不到 --px-per-pt 宣告也量不到 .slide 寬，假設投影片寬 %gpx"
            % DEFAULT_SLIDE_PX_WIDTH)


def _strip_comments(src):
    """比對假 logo 前先剝掉 HTML/CSS 註解，避免註解裡的說明文字（例如「這裡換成 [LOGO]」）誤報"""
    import re as _re
    src = _re.sub(r"<!--.*?-->", "", src, flags=_re.S)
    src = _re.sub(r"/\*.*?\*/", "", src, flags=_re.S)
    return src


# 文字佔位的假 logo：[LOGO]、[YOUR LOGO]、[公司 LOGO] 之類。
# 前面緊接英數字或 ] ) 的（例如 JS 的 icons[logo]）是程式碼取值，不算。
LOGO_PLACEHOLDER_RE = re.compile(r"(?<![\w$\])])\[[^\[\]<>{};\n]{0,20}LOGO\]", re.I)

# 不帶括號的文字佔位：<div class="logo-slot">LOGO</div>、<div class="brand-slot">品牌 LOGO</div>
# （內附模板 demo 都是這種寫法）。只認「class/id 含 logo 或 brand-slot 的元素」裡的大寫 LOGO，
# 避免把品牌規範簡報裡的正常標題（<h2>Logo</h2>、<td>公司 Logo</td>）誤判成假 logo。
# 跟 workflow.md Step 0a 的 grep 用同一個比對式；比對前先剝掉 <style>/<script>，避免程式碼誤報。
TEXT_LOGO_RE = re.compile(
    r"<[^<>]*\b(?:class|id)\s*=\s*[\"'][^\"']*(?i:logo|brand-slot)[^\"']*[\"'][^<>]*>"
    r"[^<]{0,12}LOGO\s*<")


def _strip_style_script(src):
    return re.sub(r"<(style|script)\b[^>]*>.*?</\1\s*>", "", src, flags=re.S | re.I)


def qc_html(path, content_min=CONTENT_MIN, strict=False, verbose=True):
    """檢查 HTML 預覽：假 logo 硬鎖 + 字型堆疊 + 字級換算。

    回傳 violations（list[str]）。strict=True 時第一個 logo 硬鎖失敗即 raise AssertionError
    （等同 chinese-font.md / logo-sop.md 裡那幾行 assert 的行為）。
    """
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        src = f.read()

    violations, infos, unresolved = [], [], []

    # ── 硬鎖：假 logo（模板自己會生產假 logo，所以這裡是硬鎖不是建議）────
    locks = [
        ("data:image/png;base64" in src,
         "沒有任何 base64 圖片 = logo 沒進來（Step 0 的 base64 encode 沒做或沒貼）"),
        ("YaHei UI" in src,
         "字型堆疊未指定 Microsoft YaHei UI（應為 "
         "font-family:'Microsoft YaHei UI','PingFang TC',sans-serif）"),
        (not LOGO_PLACEHOLDER_RE.search(_strip_comments(src)),
         "假 logo：偵測到 [LOGO] 這類文字佔位（logo-sop.md 明列禁止），必須換成你公司真 logo 的 base64"),
        (not TEXT_LOGO_RE.search(_strip_style_script(_strip_comments(src))),
         "假 logo：偵測到 LOGO 文字佔位（例如 <div class=\"logo-slot\">LOGO</div>、品牌 LOGO，模板 demo 的佔位沒換掉），"
         "必須換成你公司真 logo 的 base64"),
    ]
    for ok, msg in locks:
        if not ok:
            if strict:
                raise AssertionError(msg)
            violations.append("[LOGO/FONT 硬鎖] " + msg)

    for m in re.finditer(r"<img[^>]*\ssrc\s*=\s*[\"'](?!data:|https?:)([^\"']+)[\"']", src, re.I):
        violations.append(
            "[LOGO 硬鎖] line %d：<img src=\"%s\"> 用相對路徑，PPT 端會裂圖，必須改 base64"
            % (_line_of(src, m.start()), m.group(1)[:60]))

    # ── 字級 ────────────────────────────────────────────────────────────
    px_per_pt, basis = _resolve_px_per_pt(src)
    need_px = content_min * px_per_pt

    slide_pos = [m.start() for m in SLIDE_MARK_RE.finditer(src)]

    def page_of(pos):
        n = bisect_right(slide_pos, pos)
        return "第 %02d 頁" % n if n else "全域"

    cssvars = _css_vars(src)
    slide_px = px_per_pt * SLIDE_PT_WIDTH

    grouped = {}
    for m in FONT_SIZE_RE.finditer(src):
        raw = m.group(1).strip().rstrip(";").strip()
        ctx = _context_for(src, m.start())
        px, shown = _resolve_len(raw, cssvars, slide_px, px_per_pt)
        if px is None:
            unresolved.append("line %d · %s · font-size:%s"
                              % (_line_of(src, m.start()), ctx, raw[:60]))
            continue
        pt = px / px_per_pt
        # HTML 階段跟 PPTX 階段的表格 cell 判準對齊：td/th 情境套 TABLE_MIN(14pt)，
        # 不是 CONTENT_MIN(18pt) —— 原本這裡沒分流，逼著表格內文字也要 18pt，
        # 跟 qc_pptx() 那邊 table_min/"表格 cell" 的既有設計互相矛盾。
        this_min = TABLE_MIN if _is_table_cell_ctx(ctx) else content_min
        if pt >= this_min - 0.01:
            continue
        # 展開過程（var/calc/clamp）留著，方便直接知道要去改哪個變數
        expr = raw if shown == raw else "%s（%s）" % (raw[:48], shown[:60])
        if _is_exempt(ctx) or _is_exempt(raw):
            infos.append("line %d · %s · %s ≈ %.1fpt — 豁免（含 %s）"
                         % (_line_of(src, m.start()), ctx, expr, pt,
                            "/".join(EXEMPT_TOKENS)))
            continue
        grouped.setdefault((ctx, expr, round(px, 2), this_min), []).append(m.start())

    for (ctx, expr, px, this_min), positions in sorted(grouped.items(), key=lambda g: g[0][2]):
        pt = px / px_per_pt
        where = "/".join(dict.fromkeys(page_of(p) for p in positions[:3]))
        lines = ", ".join(str(_line_of(src, p)) for p in positions[:3])
        more = "" if len(positions) <= 3 else " …共 %d 處" % len(positions)
        this_need_px = this_min * px_per_pt
        violations.append(
            "[字級] %s · line %s%s · %s\n"
            "        實際 font-size:%s = %gpx ≈ %.1fpt  →  應 ≥%dpt（= %.1fpx）"
            % (where, lines, more, ctx, expr, round(px, 1), pt, this_min, this_need_px))

    if verbose:
        print("%s── HTML QC ─ %s%s" % (BOLD, os.path.basename(path), OFF))
        print("%s   換算基準：%s → 1pt = %.4fpx，%dpt 門檻 = %.1fpx%s"
              % (DIM, basis, px_per_pt, content_min, need_px, OFF))
        for i in infos:
            print("   %sℹ  %s%s" % (DIM, i, OFF))
        if unresolved:
            print("%s   ⚠  %d 條 font-size 無法靜態換算（rem/em/%% 等），這些沒被驗到，"
                  "必須人工看：%s" % (YEL, len(unresolved), OFF))
            for u in unresolved[:8]:
                print("      %s%s%s" % (YEL, u, OFF))
            if len(unresolved) > 8:
                print("      %s…另有 %d 條%s" % (YEL, len(unresolved) - 8, OFF))
        if violations:
            print("%s   ❌ %d 項 violation%s" % (RED, len(violations), OFF))
            for v in violations:
                print("   %s•%s %s" % (RED, OFF, v))
        elif unresolved:
            print("%s   ✓ 靜態檢查無違規，但有 %d 條無法驗證 — 不等於通過%s"
                  % (YEL, len(unresolved), OFF))
        else:
            print("%s   ✓ HTML QC passed%s" % (GRN, OFF))
    return violations


# ══════════════════════════════════════════════════════════════════════
#  PPTX QC
# ══════════════════════════════════════════════════════════════════════

MSO_GROUP = 6                       # MSO_SHAPE_TYPE.GROUP
TITLE_PH = (1, 3, 5)                # PP_PLACEHOLDER TITLE / CENTER_TITLE / VERTICAL_TITLE
DECOR_PH = (13, 14, 15, 16)         # SLIDE_NUMBER / HEADER / FOOTER / DATE — 裝飾，豁免字級


def _iter_shapes(shapes):
    for sh in shapes:
        try:
            is_group = sh.shape_type == MSO_GROUP
        except Exception:
            is_group = False
        if is_group:
            try:
                for sub in _iter_shapes(sh.shapes):
                    yield sub
                continue
            except Exception:
                pass
        yield sh


def _placeholder_type(shape):
    try:
        if shape.is_placeholder:
            return int(shape.placeholder_format.type)
    except Exception:
        pass
    return None


def _run_pt(run, para):
    sz = run.font.size
    if sz is None:
        sz = para.font.size
    return None if sz is None else sz / 12700.0


def _run_font(run, para):
    return run.font.name or para.font.name


def _is_title_shape(shape):
    """⚠ 不要用 magic number：PP_PLACEHOLDER 的 13 是 SLIDE_NUMBER 不是 TITLE，
    把 13 當標題會讓頁碼佔位符被判成「標題只有 9pt」的假違規。"""
    if TITLE_NAME_RE.search(shape.name or ""):
        return True
    return _placeholder_type(shape) in TITLE_PH


def _shape_exempt(shape):
    """shape 名含豁免字樣，或本身就是頁碼/頁首/頁尾/日期佔位符。"""
    return _is_exempt(shape.name) or _placeholder_type(shape) in DECOR_PH


def qc_pptx(path, title_min=TITLE_MIN, content_min=CONTENT_MIN, table_min=TABLE_MIN,
            allowed_fonts=None, verbose=True):
    """檢查 PPTX：標題/內文/表格三段字級門檻 + 字型名 + 未設字級。

    修掉舊 validate_pptx() 的四個漏洞：
      1. title_min / table_min 收了參數從來沒被引用 → 依 shape.name / placeholder / 字級分群分三群
      2. 完全不檢查 run.font.name → 中文 run 必須是 Microsoft YaHei UI
      3. sz is None 直接 continue → 改記成 violation（沒設字級 = 無法驗證 = 不合格）
      4. pt <= 10 直接 continue → 改成只有 shape.name 含 badge/pgnum/footnote 才跳過
    """
    try:
        from pptx import Presentation
    except ImportError:
        raise SystemExit("需要 python-pptx，請先執行：pip3 install python-pptx")

    allowed = set(allowed_fonts) if allowed_fonts else set(ALLOWED_CN_FONTS)
    prs = Presentation(path)
    violations, infos = [], []
    latin_fonts = {}        # 純英數 run 用非 YaHei 字型 → 彙總成一行，不逐條洗版

    for si, slide in enumerate(prs.slides, 1):
        entries = []            # (exempt, where, text, pt, font, bucket_hint)
        for shape in _iter_shapes(slide.shapes):
            name = shape.name or "?"
            exempt = _shape_exempt(shape)
            if getattr(shape, "has_table", False) and shape.has_table:
                for ri, row in enumerate(shape.table.rows, 1):
                    for ci, cell in enumerate(row.cells, 1):
                        for para in cell.text_frame.paragraphs:
                            for run in para.runs:
                                if not run.text.strip():
                                    continue
                                entries.append((exempt, "%s R%dC%d" % (name, ri, ci),
                                                run.text, _run_pt(run, para),
                                                _run_font(run, para), "table"))
                continue
            if not shape.has_text_frame:
                continue
            hint = "title" if _is_title_shape(shape) else None
            # html2pptx 轉出的表格格子內容（格子裡有徽章/圖片時，字改用文字框疊在表格上）
            # shape 名會帶 tablecell → 仍以表格門檻 14pt 檢查
            if hint is None and "tablecell" in (name or "").lower():
                hint = "table"
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    if not run.text.strip():
                        continue
                    entries.append((exempt, name, run.text, _run_pt(run, para),
                                    _run_font(run, para), hint))

        sized = [e[3] for e in entries if e[3] is not None and not e[0]]
        slide_max = max(sized) if sized else None
        named_title = any(e[5] == "title" for e in entries)

        for exempt, where, text, pt, font, hint in entries:
            snippet = text.strip().replace("\n", " ")[:24]

            # 漏洞 3：沒設字級不是「通過」，是「無法驗證」
            if pt is None:
                if exempt:
                    infos.append("P%02d [%s] '%s' 未設字級 — 豁免（裝飾元素）"
                                 % (si, where, snippet))
                else:
                    violations.append(
                        "P%02d [%s] '%s' 未設定字級（繼承母片）→ 應在 build script 明確指定 "
                        "fontSize，QC 才驗得到" % (si, where, snippet))
            else:
                # 漏洞 4：豁免條件從「≤10pt」改成「shape.name 含 badge/pgnum/footnote」
                if exempt:
                    infos.append("P%02d [%s] '%s' = %.0fpt — 豁免（裝飾元素：shape 名含 %s，"
                                 "或頁碼/頁首/頁尾/日期佔位符）"
                                 % (si, where, snippet, pt, "/".join(EXEMPT_TOKENS)))
                else:
                    # 漏洞 1：三段門檻各自套用（舊版只用 content_min）
                    if hint == "table":
                        need, label = table_min, "表格 cell"
                    elif hint == "title" or (not named_title and slide_max is not None
                                             and pt >= TITLE_CLUSTER_HINT
                                             and abs(pt - slide_max) < 0.01):
                        need, label = title_min, ("標題" if hint == "title"
                                                  else "標題（字級分群推斷：本頁最大字級）")
                    else:
                        need, label = content_min, "內文"
                    if pt < need - 0.01:
                        violations.append("P%02d [%s] %s '%s' = %.0fpt  →  應 ≥%dpt"
                                          % (si, where, label, snippet, pt, need))

            # 漏洞 2：字型名完全沒檢查
            if not exempt:
                if CJK_RE.search(text):
                    if font is None:
                        violations.append(
                            "P%02d [%s] 中文 '%s' 未指定字型 → 應為 %s"
                            % (si, where, snippet, "/".join(sorted(allowed))))
                    elif font not in allowed:
                        violations.append(
                            "P%02d [%s] 中文 '%s' 字型 = '%s'  →  應為 %s"
                            % (si, where, snippet, font, "/".join(sorted(allowed))))
                elif font is not None and font not in allowed:
                    latin_fonts[font] = latin_fonts.get(font, 0) + 1

        # 這頁到底有沒有合格標題（checklist 宣稱要確認、舊 validator 從沒查過）
        body_chars = sum(len(e[2].strip()) for e in entries if not e[0])
        if entries and body_chars >= 15 and not named_title:
            if slide_max is None or slide_max < title_min:
                violations.append(
                    "P%02d 全頁找不到 ≥%dpt 的標題（本頁最大字級 = %s）→ 標題被壓太小或漏做"
                    % (si, title_min,
                       "無" if slide_max is None else "%.0fpt" % slide_max))

    if verbose:
        print("%s── PPTX QC ─ %s%s" % (BOLD, os.path.basename(path), OFF))
        print("%s   %d slides · 門檻 標題≥%dpt / 內文≥%dpt / 表格≥%dpt · 字型 %s%s"
              % (DIM, len(prs.slides), title_min, content_min, table_min,
                 "/".join(sorted(allowed)), OFF))
        if latin_fonts:
            print("   %sℹ  純英數 run 使用非中文字型（不擋）：%s%s"
                  % (DIM, "、".join("%s ×%d" % pair for pair in
                                    sorted(latin_fonts.items(), key=lambda x: -x[1])), OFF))
        for i in infos[:20]:
            print("   %sℹ  %s%s" % (DIM, i, OFF))
        if len(infos) > 20:
            print("   %sℹ  …另有 %d 條豁免%s" % (DIM, len(infos) - 20, OFF))
        if violations:
            print("%s   ❌ %d 項 violation%s" % (RED, len(violations), OFF))
            for v in violations:
                print("   %s•%s %s" % (RED, OFF, v))
        else:
            print("%s   ✓ PPTX QC passed%s" % (GRN, OFF))
    return violations


# ══════════════════════════════════════════════════════════════════════

def main(argv):
    args = [a for a in argv[1:] if not a.startswith("-")]
    if not args:
        print(__doc__)
        return 2

    html_path = pptx_path = None
    for a in args:
        ext = os.path.splitext(a)[1].lower()
        if ext in (".html", ".htm"):
            html_path = a
        elif ext == ".pptx":
            pptx_path = a
        else:
            print("%s不認得的檔案類型：%s（只吃 .html / .pptx）%s" % (RED, a, OFF))
            return 2
    for p in (html_path, pptx_path):
        if p and not os.path.isfile(p):
            print("%s找不到檔案：%s%s" % (RED, p, OFF))
            return 2

    total = []
    if html_path:
        total += qc_html(html_path)
    if pptx_path:
        if html_path:
            print()
        try:
            total += qc_pptx(pptx_path)
        except SystemExit as e:
            print("%s%s%s" % (RED, e, OFF))
            return 2
        except Exception as e:
            print("%s讀不開 PPTX（%s: %s）— 檔案可能損毀或雲端同步還沒下載完%s"
                  % (RED, type(e).__name__, e, OFF))
            return 2

    print()
    if total:
        print("%s%s❌ 合計 %d 項 violation — 修到 0 才能回報完成（workflow.md Step 7/8）%s"
              % (BOLD, RED, len(total), OFF))
        return 1
    print("%s%s✓ 全部通過%s" % (BOLD, GRN, OFF))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
