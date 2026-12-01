# Green Big Title — 版型規格文件（layout.md 取代 analysis.md）

> **2026-09-16 v2.0 重建**：套用 `template-entry-sop.md` 排版驗收五關 G1–G5，**全套通過**。
> 舊版（v1.1 及以前）用 `clamp()+vw` 做字級、0 中文示範文字、`.slide` 用 `aspect-ratio` 隨視窗浮動、
> teal 文字直接壓在白底上（對比 1.69:1 不合格）——全部整份重建，不是補丁。舊版規格保留在本檔最下方
> 「原版」區塊（XY 點位仍可供 pptxgenjs 手動抓點參考），但**現行 CSS 一律以 `template-html/all-layouts-demo.html` 為準，不要照舊版數字做**。

**本套 1px = 1 pt（`.slide` 寬 960px = 960pt，16:9 標準 PowerPoint 換算，7.5in×13.333in）**
→ 換算層在 `:root`：`--slide-w:960px; --px-per-pt:1.0`。因為 1px=1pt，**demo CSS 裡的 px 數字可以直接當 pt 用**，
不需要再乘除，這是本套跟其他 0.75/0.8 換算比例模板的差異，抄 CSS 前留意。

> **來源**：Brand Guidelines Presentation 參考 PDF（逆向工程；原始參考檔不隨外部版附上）
> **示範文字**：「青竹設計」與階梯形 logo mark 都是虛構的示範品牌，不是真實公司
> **調性**：黑 nav bar + Teal `#2DDEC8` 大字 impact，16:9，品牌識別規範系統

---

## Design Language

- **Colors**：
  | Token | Hex | 用途 |
  |---|---|---|
  | `--teal` | `#2DDEC8` | 主色，**僅限**深底文字（黑 nav bar 上）與純色塊填色（cover 主色塊、色票、grid 背景）|
  | `--deep` | `#0D3330` | 深青，**白底文字**專用（取代 teal 直接當文字色——teal on white 對比僅 1.69:1，不合格）|
  | `--mid` | `#1DC8B0` | 中青，色票用 |
  | `--pale` | `#AAFAE5` | 淺薄荷，色票用 / 淺底測試格 |
  | `--black` `#000` / `--white` `#FFF` | — | 大字 impact 標題、色塊對比文字 |
  | `--hbkg` | `#0C0C0C` | nav bar 底色 |
  | `--ink` | `#1A1A1A` | 白底一般內文 |
  | `--line` | `#222222` | hairline 分隔線 |
  | `--note` | `#7A7A7A` | 裝飾性小字（色票說明）|
- **Fonts**：中文一律 `'Microsoft YaHei UI'` 起首（`--sans` token），大字 impact 標題（`.disp`／wordmark）用同一字族 `font-weight:900` 加粗，取代原版 `Arial Black`（中文無法用該字體）。
- **Tone**：品牌識別規範手冊調性——黑白對比強、teal 作為單一強調色、大量留白、幾何階梯形 logo mark 貫穿全套。
- **Assets**：**無可抽素材**。來源 PDF（原始參考檔不隨外部版附上）內的照片是手冊制式 stock photo 佔位圖，非品牌專屬視覺資產；全套唯一有辨識度的圖形是階梯形 logo mark，已直接以 inline SVG（viewBox `0 0 60 40`，4 個 `<rect>`）寫進 CSS/HTML 沿用，不需要另存點陣檔。`assets/` 維持空資料夾（僅 `.gitkeep` 佔位）。

## Layout Catalog

| ID | Name | 容量（N 條 × N 字）| Best for | CSS class | Source |
|----|------|------------------|----------|-----------|--------|
| 01 | 封面 Cover | 主標 ≤4 字 × 2 行（品牌名／識別規範）| 開場、品牌手冊封面 | `#s01` `.disp.t-brand` `.t-guidelines` | Slide 01 |
| 02 | 關於品牌 About（左圖右文）| 標題 ≤8 字 + 內文 ≤100 字 | 品牌介紹、單一主題說明 | `#s02` `.rt` `.body-r` | Slide 02 |
| 03 | 核心價值 Core Values（左大標＋右圖＋條列）| 3 條 ×（標題 ≤4 字 + 內文 ≤21 字）| 價值觀、原則條列（3 項封頂）| `#s03` `.t-cv` `.items` | Slide 03 |
| 04 | 語氣調性 Voice & Tone（左大標＋右圖＋底部文字）| 主標 ≤4 字 + 內文 ≤52 字 | 單一概念＋簡短說明 | `#s04` `.t-vt` `.body-b` | Slide 04 |
| 05 | 溝通指南 Comm. Guidelines（全寬大標＋右條列）| 3 條 ×（標題 ≤4 字 + 內文 ≤21 字）| 原則／守則條列（3 項封頂）| `#s05` `.t-cg` `.items-r` | Slide 05 |
| 06 | 標誌 Logo（左圖右品牌字＋說明）| 品牌字 ≤4 字 + 內文 ≤60 字 | logo 展示頁 | `#s06` `.logo-word` `.body-r` | Slide 06 |
| 07 | 標誌版本 Logo Variants（3 欄）| 說明 ≤40 字 + 3 欄 ×（標籤 ≤6 字）| logo 使用規範、多版本比較 | `#s07` `.logo-grid` `.lv` | Slide 07 |
| 08 | 色彩計畫 Color Palette（左大標＋說明＋右圖）| 主標 ≤4 字 + 內文 ≤69 字 | 色彩系統總覽頁 | `#s08` `.t-cp` `.body-cp` | Slide 08 |
| 09 | 主色系統 Primary Colors（標籤＋說明＋4 色塊）| 說明 ≤42 字 + 4 色塊 ×（色名 ≤4 字，`.u-note`）| 色票展示（4 色封頂）| `#s09` `.swatches` `.sw-cap` | Slide 09 |
| 10 | 標誌應用測試 Logo on BG（說明＋2×2 品牌色格）| 標題 ≤6 字 + 說明 ≤35 字 + 4 格 ×（品牌字 ≤4 字）| logo 對比測試、多背景驗證 | `#s10` `.grid22` `.logo-h` | Slide 10 |

> 容量欄依 **18pt 合規字級**（本套即 18px，因 1px=1pt）實測換算，公式：`每行字數=floor(框寬px÷字級px)`，
> `可容行數=floor(框高px÷(字級px×1.65))`，`容量=每行字數×可容行數`。03/05 的條列項目為單行短句設計，
> line-height 用 1.3（非長段落，chinese-font.md 的 1.65 不適用於單行清單標籤）。

## When to Use This Template

- **Audience**：品牌手冊 / 企業識別規範（Brand Guidelines）簡報對象——設計團隊、行銷窗口、需要對齊視覺規範的協作方。
- **Scenario**：品牌識別系統交付、Logo／色彩／字體使用規範說明會、新品牌上市前的內部對齊會議。
- **Emotion/feel**：專業、簡潔、黑白對比強烈，teal 作為單一高辨識度強調色，適合想傳達「有明確規範、不容妥協」調性的場合。**不適合**溫暖敘事型或大量圖片故事線的簡報（該用其他模板）。

## pptxgenjs Snippets

> ⚠️ HTML demo 的 px 是設計比例，**本套因 1px=1pt 恰好可直接當 pt 用**；pptxgenjs 預設吃「英吋」，
> 换算 `英吋 = pt / 72`。下列常數已套本 skill 的最小字級規範（標題 ≥32pt、內文 ≥18pt）。

```javascript
const pptxgen = require("pptxgenjs");

// ── 顏色常數 ──
const TEAL  = "2DDEC8";   // 僅限深底文字 / 純色塊
const DEEP  = "0D3330";   // 白底文字（取代 teal）
const MID   = "1DC8B0";
const PALE  = "AAFAE5";
const BLACK = "000000";
const WHITE = "FFFFFF";
const HBKG  = "0C0C0C";
const INK   = "1A1A1A";
const LINE  = "222222";
const NOTE  = "7A7A7A";

// ── 字級常數（FONT CONSTANTS — 只在此改，全 script 引用常數不寫裸數字）──
const FONT_COVER_TITLE = 78;  // pt（Chinese cover ≤8 chars 上限，chinese-font.md）
const FONT_CHAPTER     = 64;  // pt（chapter/impact 大標，範圍 56–72pt）
const FONT_SLIDE_TITLE = 36;  // pt（內頁標題，最小 32pt）
const FONT_ITEM_TITLE  = 22;  // pt
const FONT_CONTENT     = 20;  // pt（內文，最小 18pt）
const FONT_EYEBROW     = 12;  // pt（裝飾性眉標／頁碼，≤12pt 豁免 18pt 下限）
const FONT_CN = "Microsoft YaHei UI";

const PT_TO_IN = pt => pt / 72;

// ── 16:9 標準版面（960pt × 540pt = 13.333in × 7.5in）──
function newSlide(pptx) {
  return pptx.addSlide({ layout: "LAYOUT_WIDE" }); // pptxgenjs 內建 13.333×7.5in
}

// ── 共用元件：黑色 nav bar（左／中／右三段文字）──
function addNavBar(slide, left, center, right) {
  slide.addShape("rect", { x:0, y:0, w:13.333, h:0.83, fill:{color:HBKG} });
  slide.addText(left,   { x:0.3, y:0, w:3.5, h:0.83, fontFace:FONT_CN, fontSize:FONT_EYEBROW, bold:true, color:TEAL, valign:"middle" });
  slide.addText(center, { x:0,   y:0, w:13.333, h:0.83, align:"center", fontFace:FONT_CN, fontSize:FONT_EYEBROW, bold:true, color:TEAL, valign:"middle" });
  slide.addText(right,  { x:9.8, y:0, w:3.2, h:0.83, align:"right", fontFace:FONT_CN, fontSize:FONT_EYEBROW, bold:true, color:WHITE, valign:"middle" });
}

// ── 頁碼（裝飾性，≤12pt）──
function addPageNum(slide, n) {
  slide.addText(String(n).padStart(2,"0"), {
    x:12.3, y:6.9, w:0.7, h:0.35, align:"right",
    fontFace:FONT_CN, fontSize:FONT_EYEBROW, bold:true, color:INK
  });
}

// ── 照片佔位 ──
function addPhotoPlaceholder(slide, x, y, w, h) {
  slide.addShape("rect", { x, y, w, h, fill:{color:"C7C7C7"} });
  slide.addText("PHOTO", { x, y, w, h, align:"center", valign:"middle",
    fontFace:FONT_CN, fontSize:10, color:"8A8A8A", charSpacing:2 });
}

// ── Hairline 分隔線 ──
function addHairline(slide, x, y, w) {
  slide.addShape("line", { x, y, w, h:0, line:{color:LINE, width:1} });
}

// ── 大字 Impact 標題（cover / chapter，白底黑字或 teal 塊上黑字）──
function addDispTitle(slide, text, x, y, w, h, fontSize, color=BLACK) {
  slide.addText(text, { x, y, w, h, fontFace:FONT_CN, fontSize, bold:true, color, lineSpacingMultiple:1.06 });
}

// ── 核心價值 / 溝通指南：條列項目（標題 + 單行內文 + hairline）──
function addItemList(slide, items, x, y, w, rowH=0.55) {
  items.forEach((it, i) => {
    const ty = y + i * rowH;
    slide.addText(it.title, { x, y:ty, w, h:0.3, fontFace:FONT_CN, fontSize:FONT_ITEM_TITLE, bold:true, color:DEEP });
    slide.addText(it.desc,  { x, y:ty+0.3, w, h:0.25, fontFace:FONT_CN, fontSize:FONT_CONTENT, color:INK });
    if (i < items.length - 1) addHairline(slide, x, ty+rowH-0.03, w);
  });
}

// ── 範例：封面頁 ──
function buildCoverSlide(pptx, brandName, tagline, titleLine1, titleLine2) {
  const s = newSlide(pptx);
  s.background = { color: BLACK };
  addNavBar(s, "", "", "");
  s.addText(brandName, { x:0.3, y:0, w:3, h:0.83, fontFace:FONT_CN, fontSize:FONT_EYEBROW, bold:true, color:WHITE, valign:"middle" });
  s.addText(tagline,   { x:8, y:0, w:5, h:0.83, align:"right", fontFace:FONT_CN, fontSize:FONT_EYEBROW, color:WHITE, valign:"middle" });
  s.addShape("rect", { x:0, y:0.83, w:12.2, h:6.67, fill:{color:TEAL} });
  s.addShape("rect", { x:12.2, y:0.83, w:1.13, h:6.67, fill:{color:BLACK} });
  addDispTitle(s, titleLine1, 0.47, 1.2, 11.5, 1.2, FONT_COVER_TITLE);
  addDispTitle(s, titleLine2, 0.47, 3.0, 11.5, 1.1, FONT_CHAPTER);
  return s;
}
```

---

# 原版（2026-05-10 前，v1.0/v1.1）— ⛔ 已作廢，僅供 XY 點位追溯，不要照這個做

> 下面是 2026-09-16 重建前的規格。**字級用 clamp()+vw、0 中文示範、teal-on-white 對比不合格，
> 排版驗收五關 G1–G5 全未過**（詳見本檔最上方 v2.0 說明）。保留只為 pptxgenjs 手動抓點座標追溯
> （inches 單位的 XY 點位仍可用），**CSS 字級/顏色數字一律不要沿用，以上方 v2.0 為準**。

## 一、基礎規格

| 項目 | 值 |
|------|-----|
| 投影片尺寸 | 13.33" × 7.5"（標準 16:9 PowerPoint） |
| 主色 TEAL | `#2DDEC8` |
| 黑 BLACK | `#000000` |
| 白 WHITE | `#FFFFFF` |
| 標題欄底色 HBKG | `#0C0C0C` |
| 內文 BODY | `#1A1A1A` |
| 分隔線 LINE | `#222222` |

---

## 二、字體系統

| 層級 | fontFace | fontSize | bold | color | 用途 |
|------|----------|----------|------|-------|------|
| Hero XL | `Arial Black` | 115pt | true | BLACK | BRAND / GUIDELINES（封面） |
| Hero L | `Arial Black` | 72–78pt | true | BLACK | CORE VALUES / VOICE & TONE 等 |
| Section Title | `Arial` | 32pt | false | TEAL | About the brand |
| Item Title | `Arial` | 22–24pt | false | TEAL | 各條目標題（Creativity 等） |
| Nav Text | `Arial` | 15–16pt | false | TEAL/WHITE | 標題欄導覽文字 |
| Body | `Arial` | 13–14pt | false | BODY | 正文 |
| Page Num | `Arial` | 18pt | true | BODY | 頁碼 |

> **字體替換建議**：原始 PDF 使用幾何黑體（近似 Space Grotesk / Neue Haas Grotesk）。  
> 替換方式：在 script 中搜尋 `Arial Black` 改為目標字體名稱即可。

---

## 三、版面常數（Layout Constants）

```
HBAR_H   = 0.83"   // 標題欄高度
L_MARGIN = 0.42"   // 左邊距
R_EDGE   = 12.91"  // 右邊界
CW       = 12.49"  // 內容總寬 (R_EDGE - L_MARGIN)
COL_MID  = 6.68"   // 雙欄分割點（左欄結束 / 右欄開始）
CONTENT_TOP = 1.07" // 標題欄下方內容起始 y
PGNUM_Y  = 7.07"   // 頁碼 y 座標
```

---

## 四、共用元件

### 4-1. 標題欄 navHeader（適用 Slides 02–05）

```
BLACK 矩形：   x=0,    y=0,     w=13.33, h=0.83
左文字：       x=0.42, y=0,     w=3.50,  h=0.83  → 15pt TEAL, valign=middle
中間文字：     x=5.00, y=0,     w=3.00,  h=0.83  → 15pt TEAL, align=center, valign=middle
右文字(年份)： x=11.20,y=0,     w=1.70,  h=0.83  → 15pt WHITE bold, align=right
```

### 4-2. 分隔線 hairline

```
細矩形：w=目標寬度, h=0.012", fill=#222222
線重：視覺效果 0.75pt
```

### 4-3. 頁碼 pgNum

```
x=12.45, y=7.07, w=0.60, h=0.33
18pt BLACK bold, align=right
格式：01 / 02 / 03…（零填充）
```

---

## 五、各頁型 XY 點位

### Slide 01 — COVER（封面）

```
標題欄 BLACK：     x=0,    y=0,    w=13.33, h=0.83
Logo 色塊 A：      x=0.42, y=0.18, w=0.18,  h=0.47  fill=TEAL
Logo 色塊 B：      x=0.62, y=0.18, w=0.12,  h=0.27  fill=TEAL
品牌名稱：         x=0.98, y=0,    w=3.00,  h=0.83  16pt WHITE bold
右側標語：         x=7.80, y=0,    w=5.10,  h=0.83  14pt WHITE align=right

TEAL 主色塊：      x=0,    y=0.83, w=12.20, h=6.67
右側 BLACK 條：    x=12.20,y=0.83, w=1.13,  h=6.67

"BRAND" 文字：     x=0.47, y=1.20, w=11.5,  h=2.48  115pt BLACK bold
水平分隔線：       x=0.47, y=3.82, w=11.5
"GUIDELINES" 文字：x=0.47, y=3.92, w=11.5,  h=2.72  115pt BLACK bold
```

### Slide 02 — ABOUT（左圖 + 右文）

```
標題欄：           navHeader()
左圖區 placeholder：x=0.42, y=1.07, w=6.20,  h=6.17
右標題：           x=7.40, y=3.50, w=5.50,  h=0.60  32pt TEAL
hairline：         x=7.40, y=4.18, w=5.50
右內文：           x=7.40, y=4.32, w=5.50,  h=2.60  14pt BODY
頁碼：             pgNum(2)
```

### Slide 03 — CORE VALUES（分割：左文 + 右圖+清單）

```
標題欄：           navHeader()
大 Logo 色塊 A：   x=0.42, y=1.07, w=0.60,  h=0.85  fill=TEAL
大 Logo 色塊 B：   x=1.05, y=1.07, w=0.45,  h=0.50  fill=TEAL
"CORE\nVALUES"：   x=0.42, y=4.78, w=5.80,  h=2.45  75pt BLACK bold
右圖 placeholder： x=6.68, y=1.07, w=6.22,  h=3.05

條目 1 標題：      x=6.68, y=4.28, w=3.00,  h=0.48  24pt TEAL
條目 1 說明：      x=9.78, y=4.28, w=3.12,  h=0.48  13pt BODY
hairline：         x=6.68, y=4.82, w=6.22

條目 2 標題：      x=6.68, y=4.95, w=3.00,  h=0.48  24pt TEAL
條目 2 說明：      x=9.78, y=4.95, w=3.12,  h=0.48  13pt BODY
hairline：         x=6.68, y=5.49, w=6.22

條目 3 標題：      x=6.68, y=5.62, w=3.00,  h=0.48  24pt TEAL
條目 3 說明：      x=9.78, y=5.62, w=3.12,  h=0.48  13pt BODY
hairline：         x=6.68, y=6.18, w=6.22

頁碼：             pgNum(3)
```

### Slide 04 — VOICE & TONE（大標題 + 右圖 + 底部文字）

```
標題欄：           navHeader()
"VOICE &\nTONE"：  x=0.42, y=1.50, w=6.20,  h=3.85  78pt BLACK bold
右圖 placeholder： x=7.60, y=1.07, w=5.30,  h=3.70
底部 hairline：    x=0.42, y=5.57, w=12.48
底部內文：         x=0.42, y=5.78, w=5.50,  h=1.20  14pt BODY
頁碼：             pgNum(4)
```

### Slide 05 — COMMUNICATION GUIDELINES（大標題 + 右側三條目）

```
標題欄：           navHeader()
"COMMUNICATION\nGUIDELINES"：x=0.42, y=1.40, w=8.50, h=3.30  72pt BLACK bold

右欄 x 起點：      6.42"
右欄寬度：         6.48"

條目 1 標題：      x=6.42, y=4.22, w=6.48, h=0.42  22pt TEAL
條目 1 說明：      x=6.42, y=4.68, w=6.48, h=0.32  13pt BODY
hairline：         x=6.42, y=5.04, w=6.48

條目 2 標題：      x=6.42, y=5.18, w=6.48, h=0.42  22pt TEAL
條目 2 說明：      x=6.42, y=5.64, w=6.48, h=0.32  13pt BODY
hairline：         x=6.42, y=6.00, w=6.48

條目 3 標題：      x=6.42, y=6.14, w=6.48, h=0.42  22pt TEAL
條目 3 說明：      x=6.42, y=6.60, w=6.48, h=0.32  13pt BODY
hairline：         x=6.42, y=6.96, w=6.48

頁碼：             pgNum(5)
```

### Slide 06 — LOGO（左圖 + 右：大字 LOGO + logo mark + 說明）

```
標題欄：           navHeader()
左圖 placeholder： x=0.42, y=1.07, w=5.33,  h=6.17
右大字 "LOGO"：    x=6.93, y=2.70, w=4.00,  h=1.50  72pt BLACK bold
右 logo mark：     x=9.80, y=1.95, w=2.10,  h=1.65  fill=TEAL
右說明：           x=6.93, y=4.75, w=5.98,  h=1.20  14pt BODY
頁碼：             pgNum(6)
```

### Slide 07 — LOGO VARIANTS（3 欄：Primary / Secondary / Submark）

```
標題欄：           navHeader()
左欄（Primary）：  x=1.33, y=2.10  → icon 上 + 2 行 wordmark 下
中欄（Secondary）：x=5.67, y=3.20  → icon 左 + 1 行 wordmark 右（水平排）
右欄（Submark）：  x=9.33, y=1.90  → large icon only
各欄標籤：         icon 下方, 14pt BODY align=center
頁碼：             pgNum(7)
```

### Slide 08 — COLOR PALETTE（左：大標 + 說明 / 右：圖片）

```
標題欄：           navHeader()
左大字 "COLOR\nPALETTE"：x=0.42, y=1.35, w=6.16, h=4.50  72pt BLACK bold
底部 hairline：    x=0.42, y=5.85, w=6.16
底部說明：         x=0.42, y=6.02, w=6.16, h=0.90  14pt BODY
右圖 placeholder： x=8.68, y=1.07, w=4.23, h=6.00
頁碼：             pgNum(8)
```

### Slide 09 — PRIMARY COLORS（標籤 + 分隔線 + 4 色塊）

```
標題欄：           navHeader()
小標籤 "Primary colors"：x=0.42, y=1.20, w=3.00, h=0.40  15pt BODY
hairline：         x=0.42, y=1.65, w=12.49
色塊 1（Deep Teal）：x=0.42, y=1.95, w=2.83, h=5.25  fill=#0D3330
色塊 2（Mid Teal）： x=3.45, y=1.95, w=2.83, h=5.25  fill=#1DC8B0
色塊 3（Teal）：     x=6.48, y=1.95, w=2.83, h=5.25  fill=#2DDEC8
色塊 4（Pale Mint）：x=9.51, y=1.95, w=2.83, h=5.25  fill=#AAFAE5
頁碼：             pgNum(9)
```

### Slide 10 — LOGO ON BACKGROUNDS（2×2 品牌色測試格）

```
標題欄：           navHeader()
Grid 2×2：         x=0.75, y=1.07, w=12.07, h=6.13
  左上 Teal bg：   fill=#2DDEC8  → logo icon+text in BLACK
  右上 Black bg：  fill=#000000  → logo icon+text in TEAL
  左下 Deep bg：   fill=#0D3330  → logo icon+text in TEAL
  右下 Pale bg：   fill=#AAFAE5  → logo icon+text in BLACK
各格 logo mark：   height≈0.42"（icon）16pt WHITE/BLACK/TEAL 水平排
頁碼：             pgNum(10)
```

---

## 五點五、Logo Mark 幾何結構

```
Logo mark = 3 階梯形色塊 + 底部門形缺口

SVG viewBox "0 0 60 40"（比例：寬=1.5×高）
  Block A（頂）：  x=20 y=0  w=20 h=13
  Block B（中）：  x=8  y=12 w=44 h=13
  Block C（底左）：x=0  y=24 w=35 h=16
  Block D（底右）：x=43 y=24 w=17 h=16
  Gap（門形缺口）：x=35～43（空隙），y=24 底部 → 形成 arch doorway 效果

注意：原 PDF 使用向量路徑，staircase 邊緣比上述 4 rect 更精準。
4 rect 近似已足夠用於 pptxgenjs 生成。
```

---

## 六、版型使用方式（layout / content 分離）

```javascript
// 1. 固定版型常數（本檔）
const LAYOUT = {
  slide02: {
    rightTitle: { x: 7.40, y: 3.50, w: 5.50, h: 0.60, fontSize: 32, color: TEAL },
    hairline:   { x: 7.40, y: 4.18, w: 5.50 },
    body:       { x: 7.40, y: 4.32, w: 5.50, h: 2.60, fontSize: 14 }
  }
  // ...
};

// 2. 分離的內容物件
const CONTENT = {
  slide02: {
    rightTitle: 'About the brand',
    body: 'Introduce the client...'
  }
};

// 3. 生成時只做代入，不動版型
s.addText(CONTENT.slide02.rightTitle, LAYOUT.slide02.rightTitle);
```

---

## 七、版本紀錄

- **v1.1 / 2026-05-10**：補 Slide 06–10（Logo / Logo Variants / Color Palette / Primary Colors / Logo on BG）；補 Logo Mark 幾何結構；建 `template-html/all-layouts-demo.html`（10 版型 HTML demo）
- **v1.0 / 2026-04-24**：初版，從 Brand Guidelines PDF 逆向工程，5 種頁型完整記錄
