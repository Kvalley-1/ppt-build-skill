# Template Entry SOP (core-layouts 入庫)

> **改版重點**：新增「排版驗收五關」。**五關任一 fail → 不准入庫、不准標 ✅、不准進選型表。**
> 改版原因見文末〈為什麼要有這五關〉——早期有 HTML demo 的模板，當年入庫時零排版驗收，
> 結果全部踩線，其中 `creative-brief-agency` 整套 render 不出來卻掛著「✅ 完整」在選單裡兩個月。

**動手前必讀**：`chinese-font.md`（同資料夾）。字級/字重/行高的數字以那份為準，本 SOP 只負責「擋住不合格的」。

---

## When to Trigger

- 使用者說「這個模板入庫」/「留給大家用」/「模板入庫」
- Agent consumed a new template during a PPT job and wants to promote it to the shared library
- 使用者提供自己的 PPT/PDF 模板（例如自家公司的品牌模板），並同意入庫

## Library Location

`~/.claude/skills/ppt-build/core-layouts/`

---

## 8-Step Entry Checklist

**Copy this into your response when starting template entry:**

```
Template Entry Progress:
- [ ] Step 1: Unpack source file + save to sample-pages/
- [ ] Step 2: Vision-read design language (colors, fonts, layout types, tone)
- [ ] Step 3: Extract assets (backgrounds, icons) → assets/
- [ ] Step 4: Build all-layouts-demo.html（自包 HTML，含 :root 換算層 + 中文示範文字）
- [ ] Step 5: ⛔ 排版驗收五關 G1–G5 —— 全綠才准往下走
- [ ] Step 6: Write analysis.md（含 Layout Catalog「容量」欄，數字由 Step 5 的 render 量出來）
- [ ] Step 7: pptxgenjs Snippets 寫進 analysis.md（不建 helper.js）
- [ ] Step 8: Update core-layouts/README.md（模板一覽 + 選型表 + 版本紀錄）
```

⚠️ Step 5 沒過就跳到 Step 8 = 把壞模板塞進選單。這正是全庫稽核抓到的事故。

---

## Step Details

### Step 1: Unpack

```bash
# For PPTX
unzip -o "source.pptx" -d pptx_extracted/
cp "source.pptx" sample-pages/original.pptx      # 留原檔（自己留存用）

# For PDF
cp "source.pdf" sample-pages/original.pdf
```

> 原檔是你自己的參考資料。若這份 skill 要分享給別人，第三方模板的原檔不要一起散布。

### Step 2: Vision-read design language

Capture:
- Color palette (hex values + names)
- Font system (heading / body / accent)
- Layout types per slide (cover, chapter, detail, table, quote, etc.)
- Overall tone (minimal / vibrant / formal / creative)

### Step 3: Extract assets

Save to `assets/`：`bg-*.png`（背景）／`icon-*.png`（重複出現的 icon）。
> 註：全庫稽核時發現所有模板的 `assets/` 全是空的——這步從來沒人做過。沒素材可抽就在 analysis.md 寫明「無可抽素材」，不要留空資料夾裝樣子。

### Step 4: Build all-layouts-demo.html ⭐

Single self-contained HTML file showing ALL layout variants.

必備結構（缺一項 Step 5 直接擋）：

```css
:root{
  /* ── px→pt 換算層：沒有這段，字級就無法稽核 ────────────────
     16:9 投影片 = 960pt 寬；A4 直式 = 595.4pt 寬
     本套 .slide 寬 1280px → 1px = 960/1280 = 0.75pt          */
  --slide-w:    1280px;
  --px-per-pt:  0.75;      /* 1px 換算成幾 pt（pt = px × 此值）*/
  --pt:         1.33333px; /* 1pt 換算成幾 px；用法 font-size: calc(18 * var(--pt)) */

  /* ── 中文排版基準（數字出處：chinese-font.md）── */
  --lh-body:     1.65;
  --lh-bullet:   1.75;
  --ls-cn-head:  0.05em;
}
```

其餘要求：
- All CSS inline in `<style>` block；all images base64 encoded
- 每個版型一個 `<section class="slide slide-<name>">`；slides 垂直捲動好 review
- `.slide` **必須是固定 px 寬高**（如 `width:1280px; height:720px`）。
  ❌ 不准用 `min(95vw, …)` / `aspect-ratio` 讓它隨視窗浮動——寬度會浮動，pt 換算就無意義，字級永遠稽核不了
- 版型內文字級**只准用 px**（可包 `calc()`）。❌ 禁 `clamp()` / `%` / `vw` / `em`
- **檢視器外殼**（頁籤、頁碼標籤、快捷鍵提示）全部包進 `<div id="viewer">`，與投影片內容分離
- 示範文字用**中文**（見 G3）
- （選用）有安裝 ui-ux-pro-max skill 的話，可用它 QA CSS structure and token consistency

Save to: `template-html/all-layouts-demo.html`

---

## Step 5 ⛔ 排版驗收五關（Layout Acceptance Gates）

> **任一 fail → 不准入庫。** 沒有「先入庫之後再修」這個選項——一旦標了 ✅ 就會有人拿去做客戶簡報。
> 沒過的模板只能標 `📄 analysis only` 或 `⚠️ 損壞待修`，且**不准出現在 README 的選型表**。

| 關卡 | 擋什麼 | 判定 |
|------|--------|------|
| **G1** | 字級太小、且根本無法稽核 | `:root` 有 `--slide-w` + `--px-per-pt`；全檔 `font-size` 掃描；任一內文 < 18pt equiv → fail |
| **G2** | 中文字型沒指定 | 每條 `font-family` 都以 `'Microsoft YaHei UI'` 起首 |
| **G3** | 從沒被中文測過 | demo 可見文字 ≥300 個中日韓字，且沒有任何版型是 0 中文 |
| **G4** | 沒人真的看過長什麼樣 | render PNG 進 `sample-pages/render-*.png`，**Read 每張用眼睛看**，無元素重疊/爆框/裁切 |
| **G5** | 淺底文字看不清 | 淺底上的文字對比 ≥ 3:1 |

### G1｜字級下限 18pt equiv

換算：`pt = px × --px-per-pt`。18pt 內文在 1280px 寬的 16:9 版面 = 24px。

下限（出處 `chinese-font.md`，不得自行放寬）：

| 元素 | 下限 |
|------|------|
| 內頁標題 | 32pt（目標 36pt）|
| 內文 / 條列 / 說明 | **18pt**（目標 20pt）|
| 表格 cell | 14pt |
| 註腳 / 眉標 / 頁碼（裝飾性，不承載必要資訊）| ≤12pt 可，但需掛 `.u-note` / `.u-eyebrow` / `.u-pagenum` class |
| 檢視器外殼（`#viewer` 內）| 不受限，不納入稽核 |

塞不下時 → **拆頁，不縮字**。

### G2｜字型堆疊

```css
font-family: 'Microsoft YaHei UI', 'PingFang TC', 'Noto Sans TC', sans-serif;
```

必須**以 `'Microsoft YaHei UI'` 開頭**。用 `var(--font-cn)` 可以，但變數本身要以它開頭。
> macOS 預覽會 fallback 到 PingFang TC、看起來偏細——**那是正常的，不要因此改字體**。細節見 `chinese-font.md`〈macOS HTML 預覽中文字重失真〉。

### G3｜中文示範文字

英文原稿逆向出來的模板，**不灌中文就等於沒測**。中文字密、無字間空隙，同 pt 下視覺重量完全不同，
英文排得好好的框，換中文就爆。所以 demo 的示範文字必須是中文，不是英文 lorem。

- 全檔可見文字（扣掉 `<style>` / `<script>` / 註解）≥ **300** 個中日韓字
- **每個版型至少要有中文內文**——不准有版型是 0 中文
- ⚠️ CSS 註解裡的中文**不算**。`creative-brief-agency` 全檔 189 個中文字全在註解，可見文字 0 字，照樣算 fail

### G4｜render PNG + 人眼確認

**只讀 CSS 就宣稱「排版沒問題」= 不算驗收。** 必須 render 出來看。

```bash
# 1) 一次 render 全頁（視窗高度設到蓋過整份，例：20 頁 × 800px ≈ 17000）
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --hide-scrollbars \
  --window-size=1400,17000 \
  --screenshot=/tmp/full.png --virtual-time-budget=6000 \
  "file:///…/template-html/all-layouts-demo.html"

# 2) 逐版型切出來（sips 是 macOS 內建；還沒有 sample-pages/ 就先建）
mkdir -p sample-pages
cp /tmp/full.png sample-pages/render-E.png
sips -c 800 1400 --cropOffset <該版型的 y 座標> 0 sample-pages/render-E.png
```

> 🔴 **`--screenshot` 加 `#anchor` 在 headless 下不會跳頁**（試過，三張截圖 byte 數一模一樣＝都是頁首）。
> 只能「整頁 render 一次 → sips 裁切」。別在這裡浪費時間重試 fragment。

**接著把每張 PNG `Read` 進來用眼睛看**，逐項確認：
- [ ] 沒有文字疊到文字 / 疊到圖 / 疊到色塊
- [ ] 沒有文字被容器裁掉（爆框）
- [ ] 中文沒有在奇怪的地方斷行（標題一律用 `<br>` 手動斷，見 `chinese-font.md`）
- [ ] 最小的那行字，用「投影在會議室中後排」的標準看得清楚

存進 `sample-pages/render-<版型代號>.png`。
> 命名要用 `render-` 前綴：`sample-pages/` 裡的 `slide-01.png` 那種是**原始來源掃圖**，不是你的驗收證據，兩者不能混。

### G5｜對比 ≥ 3:1

淺底（米、淺灰、淺藍、白）上的文字最容易翻車——設計稿在 Retina 上很美，投影機一打就消失。

```bash
python3 - <<'EOF'
def L(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    c=[x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4 for x in c]
    return .2126*c[0]+.7152*c[1]+.0722*c[2]
def ratio(fg,bg):
    a,b=L(fg),L(bg); a,b=max(a,b),min(a,b); return (a+.05)/(b+.05)
# 把 demo 裡每一組「淺底 + 其上文字」列進來
for fg,bg,name in [('#6E7194','#F0F7FF','muted on light-blue'),
                   ('#30334E','#F0F7FF','body on light-blue')]:
    r=ratio(fg,bg); print(f"{name:24} {r:5.2f}:1  {'OK' if r>=3 else 'FAIL'}")
EOF
```

大字（≥24pt）3:1 為下限；內文建議拉到 4.5:1。低於 3:1 → 換色，不要靠加粗硬撐。

### 一鍵跑 G1–G4

G1–G4 可以靜態稽核。把下面存成暫存檔跑（**不要**存進 core-layouts/ 或 skill 資料夾）：

```bash
python3 /tmp/gate.py <模板>/template-html/all-layouts-demo.html        # 16:9
python3 /tmp/gate.py <模板>/template-html/all-layouts-demo.html 595.4  # A4 直式
```

```python
#!/usr/bin/env python3
"""core-layouts 入庫驗收 G1–G4（G5 對比另跑）。用法：gate.py <demo.html> [投影片寬pt，預設960]"""
import re, sys, glob, os
f = sys.argv[1]; SLIDE_PT = float(sys.argv[2]) if len(sys.argv) > 2 else 960.0
src = open(f, encoding='utf-8', errors='replace').read()
src = re.sub(r'data:[^"\')]{200,}', 'data:[stripped]', src)      # 去 base64，免得正則爆掉
css = re.sub(r'/\*.*?\*/', '', src, flags=re.S)
css = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', css, flags=re.S)) or css
fail = []

CHROME = re.compile(r'(^|[\s,>])#|\.(slide-label|demo-title|demo-sub|nav|pnum|tabs|kbd)', re.I)
NOTE   = re.compile(r'\.(u-note|u-eyebrow|u-pagenum|label-sm|kicker|eyb)', re.I)
TABLE  = re.compile(r'\b(td|th)\b|\.(cell|ctbl|ftbl|tbl)', re.I)

# ── G1 ──
if '--slide-w' not in css or '--px-per-pt' not in css:
    fail.append("G1 :root 未宣告 --slide-w / --px-per-pt → 字級無法換算 pt，本關無法稽核")
m = re.search(r'--px-per-pt:\s*([0-9.]+)', css); ppp = float(m.group(1)) if m else None
rules  = re.findall(r'([^{}]+)\{([^}]*)\}', css)
inline = [('[inline]', b) for b in re.findall(r'style="([^"]*)"', src)]
bad_unit, small, tbl = [], [], []
for sel, bodytxt in rules + inline:
    fs = re.search(r'font-size:\s*([^;}]+)', bodytxt)
    if not fs: continue
    v, sel = fs.group(1).strip(), sel.strip()
    if CHROME.search(sel): continue
    if re.search(r'clamp\(|%|vw|vh|em\b', v): bad_unit.append((sel[:40], v)); continue
    px = re.match(r'([0-9.]+)px', v)
    if not px or not ppp: continue
    pt = float(px.group(1)) * ppp
    if NOTE.search(sel) and pt <= 12: continue
    if TABLE.search(sel):
        if pt < 14: tbl.append((sel[:40], pt))
        continue
    if pt < 18: small.append((sel[:40], pt))
if bad_unit: fail.append(f"G1 {len(bad_unit)} 處 font-size 用不可靜態稽核的單位（只准 px）：{bad_unit[:2]}")
if small:
    w = min(small, key=lambda x: x[1]); fail.append(f"G1 {len(small)} 處內文 < 18pt equiv；最小 {w[1]:.1f}pt @ `{w[0]}`")
if tbl:
    w = min(tbl, key=lambda x: x[1]);   fail.append(f"G1 {len(tbl)} 處表格 cell < 14pt；最小 {w[1]:.1f}pt @ `{w[0]}`")

# ── G2 ──
YAHEI = ("'microsoft yahei ui'", '"microsoft yahei ui"')
varmap = {k: v.strip() for k, v in re.findall(r'(--[\w-]+):\s*([^;}]+)', css)}
def resolve(x, d=0):
    x = x.strip(); mv = re.fullmatch(r'var\((--[\w-]+)\)', x)
    return resolve(varmap.get(mv.group(1), ''), d + 1) if mv and d < 5 else x
fams = [resolve(x) for x in re.findall(r'font-family\s*:\s*([^;}\n]+)', css)]
bad = [x for x in fams if x and not x.lower().startswith(YAHEI)]
if not fams: fail.append("G2 全檔沒有任何 font-family 宣告")
elif bad:    fail.append(f"G2 {len(bad)}/{len(fams)} 條 font-family 未以 'Microsoft YaHei UI' 起首：{bad[:2]}")

# ── G3 ──
body = re.sub(r'<style.*?</style>|<script.*?</script>|<!--.*?-->', '', src, flags=re.S)
cjk = len(re.findall(r'[一-鿿]', re.sub(r'<[^>]+>', ' ', body)))
if cjk < 300: fail.append(f"G3 demo 可見文字僅 {cjk} 個中日韓字（需 ≥300）→ 這套從沒被中文測過")

# ── G4 ──
d = os.path.dirname(os.path.dirname(os.path.abspath(f)))
if not glob.glob(os.path.join(d, 'sample-pages', 'render-*.png')):
    fail.append("G4 sample-pages/ 無 render-*.png → 未 render、未人眼確認重疊")

print(("❌ BLOCKED — " if fail else "✅ G1–G4 PASS — ") + os.path.basename(d))
for x in fail: print("   " + x)
sys.exit(1 if fail else 0)
```

> 腳本綠燈 ≠ 通過。**G4 的「人眼看過 PNG」和 G5 的對比表，腳本驗不了，要自己做完才算數。**

---

### Step 6: analysis.md

Must contain:

```markdown
## Design Language
- Colors: (hex + token names)
- Fonts: (heading / body / accent + fallbacks)
- Tone: (description)

## Layout Catalog
| ID | Name | 容量（N 條 × N 字）| Best for | CSS class | Source |
|----|------|------------------|----------|-----------|--------|

## When to Use This Template
- Audience:
- Scenario:
- Emotion/feel:

## pptxgenjs Snippets
(key coordinate values and shape configs)
```

#### 🔴「容量」欄怎麼填（強制，不准填氛圍形容詞）

「Best for」寫的是**氣氛**（適合開場、適合數據）；「容量」寫的是**這個版面到底裝得下多少字**。
沒有容量欄，agent 就沒有基準判斷「這頁內容量配不配得上這個版面」，只能硬塞，然後縮字級——
這正是全庫字級失守的源頭。

格式：`N 條 × N 字`，必要時補主標/金句上限。例：
- `3 條 × 60 字`（三張卡，每張內文 60 中文字）
- `4 條 ×（標題 ≤14 字 + 內文 ≤80 字）`
- `主標 ≤10 字 × 2 行 + 副標 ≤40 字`（封面）

量法（**在 18pt 合規前提下量，不是照 demo 現在的字級量**）：

```
一個中文字寬 = 字級px（1em）
每行字數     = floor(文字框寬px ÷ 字級px)
行距         = 字級px × --lh-body（1.65～1.7）
可容行數     = floor(文字框高px ÷ 行距)
容量         = 每行字數 × 可容行數
```

以 1280px 寬的 16:9 為例，內文 18pt = 24px、行距 ≈ 41px：
610px 寬的欄 → 每行 25 字；410px 高 → 10 行；扣兩個段距 → 約 200 字。

⚠️ 兩個常見錯誤：
1. **照 demo 現有字級量** → demo 若是英文原稿逆向（常見 9–12pt），量出來的容量會灌水 2–4 倍。
   換算：`合規容量 ≈ demo容量 × (demo字級pt ÷ 18)²`（寬高都縮，所以是平方）。
2. **用英文字數當中文字數** → 中文一字約等於兩個英文字元寬，直接砍半。

### Step 7: pptxgenjs Snippets（取代 helper.js）

把常用 pptxgenjs 函數（addStdHeader、addLogo、色彩常數等）直接寫進 analysis.md 的「pptxgenjs Snippets」段。
不建立獨立 helper.js — agent 讀 analysis.md 時自然看到，無需 import，無依賴風險。

Snippets 裡的字級常數**必須已套本 skill 的最小值**（標題 ≥32pt、內文 ≥18pt、表格 ≥14pt），
並註明「HTML demo 的 px 是設計比例、不是 PPTX pt」。

### Step 8: Update README.md

In `core-layouts/README.md`:
- 模板一覽加一列：資料夾、名稱/調性、版面、主色、**檔案狀態**、**排版驗收**（G1–G5 結果 + 日期）
- 更新開頭的「共 N 套」
- **只有五關全過**才准加進「怎麼選模板」三張選型表
- 若這是自家品牌提案模板：在模板一覽的「名稱 / 調性」欄加註 **`自家品牌｜企業培訓／顧問提案預設`**（全庫只能有一套）。workflow.md Step 4 就是靠這個標註找預設模板
- Bump version number + date in version log

---

## Required Folder Structure

```
core-layouts/<template-name>/
├── analysis.md                    ← design DNA + layout catalog（含「容量」欄）
├── template-html/
│   └── all-layouts-demo.html      ← ⭐ 自包 HTML，含 :root 換算層
├── sample-pages/
│   ├── original.pdf               ← 原檔（自己留存；外部版不附第三方原檔）
│   ├── original.pptx              ← 來源是 PPTX 時留存（同上）
│   └── render-<版型>.png          ← ⭐ G4 驗收證據，必留
├── assets/
│   ├── bg-*.png
│   └── icon-*.png
└── (no helper.js — pptxgenjs 函數寫進 analysis.md Snippets 區)
```

`render-*.png` 從「驗收證據」的角度是必要的：沒有它就無法證明有人真的看過這套模板長什麼樣。
（若你自己有 `original.pdf`，逐頁圖可用 `pdftoppm` 隨時再生，不必存。）

## Status Definitions

| 標記 | 條件 |
|------|------|
| ✅ 完整 | analysis.md + all-layouts-demo.html + sample-pages/ **且 G1–G5 全過**。只有這個狀態能進選型表 |
| 🔧 驗收中 | 檔案齊，但五關還沒全過。**不准進選型表** |
| 📄 analysis only | 只有 analysis.md，尚未拆 HTML demo |
| ⚠️ 損壞待修 | demo 存在但 render 不出來 / 排版塌掉。**從選型表移除**，並在 README 註明壞在哪一行 |

🔴 **「有檔案」不等於「✅ 完整」。** 舊定義只看檔案在不在，於是壞模板照樣掛 ✅ 進選單。

---

## 為什麼要有這五關（全庫稽核實錄）

改版前的 Step 4 只要求「CSS inline、圖片 base64、可捲動、call ui-ux-pro-max」——
**沒有任何一條跟排版可讀性有關**，`chinese-font.md` 在整份 SOP 裡一次都沒被引用。
結果當時有 HTML demo 的模板，全部是「英文原稿逆向 → 直接入庫 → 標 ✅ → 進選單」。實測：

| 症狀 | 實例 |
|------|------|
| 整套 render 不出來 | `creative-brief-agency`：`.page{font-size:1px}`（作者原意應是 `1cqw`），導致子元素 `960%`/`1200%` 全塌 → 封面主標 17.7pt、內文 1.5pt、圖說 1.4pt |
| 從沒被中文測過 | `accenture-style` / `gradient-pitch-bw` / `creative-brief-agency` 可見中文字數 = **0** |
| 內文遠低於 18pt | `accenture-style` 最小 6.8pt、`gradient-pitch-bw` 6.0pt |
| 字級根本無法稽核 | 多套用 `clamp()`+`vw`（隨視窗浮動）或 `%`；px→pt 比例各套不同（1.04 / 1.25 / 1.27 / 1.33），沒有換算層就沒有共同基準 |
| 中文字型沒指定 | 稽核當時只有 `sap-apphaus` 的字型堆疊是對的 |
| 沒人看過長什麼樣 | 全庫 0 張 demo render 存證 |
| Step 3 從沒執行 | 稽核當時全庫 `assets/` 全空 |

**這五關就是上面每一條的對應鎖。** 擋在入庫前，比事後在客戶簡報上發現便宜太多。

---
---

# 原版（改版前）— ⛔ 已作廢，僅供追溯，不要照這個做

> 下面是改版前的 7-step SOP。**它沒有任何排版驗收**，照它做出來的模板就是上表那些問題。
> 保留只為版本追溯。**執行請一律用上半部的 8-step 版本。**

## 7-Step Entry Checklist（作廢）

```
Template Entry Progress:
- [ ] Step 1: Unpack source file + save to sample-pages/
- [ ] Step 2: Vision-read design language (colors, fonts, layout types, tone)
- [ ] Step 3: Extract assets (backgrounds, icons) → assets/
- [ ] Step 4: Build all-layouts-demo.html (core action — all layouts in one self-contained HTML)
- [ ] Step 5: Write analysis.md (design DNA + layout catalog + pptxgenjs snippets)
- [ ] Step 6: Write helper.js (pptxgenjs function library)
- [ ] Step 7: Update core-layouts/README.md (add to table, update selection guides)
```

### Step 4: Build all-layouts-demo.html（作廢版要求）

Requirements:
- All CSS inline in `<style>` block
- All images base64 encoded
- Each layout as a `<section class="slide slide-<name>">` block
- Slides scroll vertically for easy review
- Call ui-ux-pro-max to QA CSS structure and token consistency

### Step 5: analysis.md（作廢版格式，無「容量」欄）

```markdown
## Layout Catalog
| ID | Name | Best for | CSS class | Source |
|----|------|----------|-----------|--------|
```

### 作廢版 Status Definitions

- ✅ 完整: has analysis.md + all-layouts-demo.html + sample-pages/
- 📄 analysis only: has analysis.md only (HTML demo not yet built)

> 這組定義只查「檔案在不在」，不查「打開來能不能看」——`creative-brief-agency` 就是這樣拿到 ✅ 的。

### 作廢版對 PNG 的態度

> 原文：「PNG screenshots: optional. Renderable from PDF anytime with `pdftoppm`. Don't generate all pages automatically.」

這句話把「render 出來看一眼」變成可選項，是 G4 缺席的直接原因。新版改為**必要**。
