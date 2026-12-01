# Section AI Proficiency Report 風 — 設計指引

> ⚠️ **非官方風格研究**：本套只是參考 Section 公開發布的《The AI Proficiency Report》的版面調性，自行重建的排版練習，與 Section 無任何合作或授權關係。不含其 Logo、攝影、肖像、報告原文或調查數據：demo 裡的文字、分類名稱和百分比全是自編的示意內容（頁尾標有「示意數據」），商標屬原所有人。

> **2026-09-16 改版**：依 template-entry-sop.md（8-step + G1–G5 排版驗收五關）重新入庫。
> template-html/all-layouts-demo.html 已建立（7 版型）、sample-pages/render-*.png 已 render 並人眼確認、
> G1–G5 全數通過。舊版（2026-04-16，僅有 pptxgenjs 座標筆記、無 HTML demo、無中文驗證）已作廢，外部版不收錄。

來源：Section《The AI Proficiency Report 2024》公開 PDF（原始參考檔不隨外部版附上；下表 Source 欄是原稿頁碼，若你自己有原始檔可對照。PDF 原始頁面為 Letter 612×792pt；本套改採 A4 直式 595.4×841.7pt 作為模板標準尺寸，不沿用來源的 Letter 尺寸）
調性：純黑底 + 螢光粉紫綠黃拼貼 + 襯線大標（English display serif 精神，中文以 Yahei UI 為主字體，見下方字體說明）
適用：研究報告、產業洞察、趨勢觀點、品牌思想領導內容
版面：A4 直式（8.27 × 11.69 in = 595.4 × 841.7 pt）
版本：v2.0 / 2026-09-16

---

## 〇、px→pt 換算層（對應 template-html/all-layouts-demo.html 的 :root）

```css
:root{
  --slide-w:    794px;    /* A4 直式寬（595.4pt × 4/3，96dpi 標準換算）*/
  --slide-h:    1122px;   /* A4 直式高（841.7pt × 4/3）*/
  --px-per-pt:  0.75;     /* pt = px × 0.75（與版面寬高比無關，96dpi 通用換算）*/
  --pt:         1.33333px;

  --lh-body:    1.65;
  --lh-bullet:  1.75;
  --ls-cn-head: 0.05em;
}
```

驗收指令（G1–G4 靜態稽核；gate.py 的內容在 template-entry-sop.md〈一鍵跑 G1–G4〉，先存成暫存檔，在 ppt-build/ 根目錄執行）：
```bash
python3 /tmp/gate.py core-layouts/section-ai-proficiency-report/template-html/all-layouts-demo.html 595.4
```

---

## 一、Design Language

### 色票

| Token | Hex | 用途 |
|---|---|---|
| BG_BLACK | #0A0A0A | 封面 / 深底 |
| BG_LIGHT | #EDEDF3 | 內容頁淺底（暖灰白，接近原稿）|
| WHITE | #FAFAFA | 深底上的白字 |
| INK | #1A1A1E | 淺底上的內文黑 |
| MUTED_DARK | #9CA3AF | 深底次要文字 |
| MUTED_LIGHT | #5B5B66 | 淺底次要文字 |
| NEON_PINK | #E826D2 | 強調色／icon／圖表分塊／細線（不直接承載淺色文字的大面積卡片底）|
| NEON_LIME | #C5FF3A | 強調色／卡片底（配黑字）|
| NEON_CYAN | #40E8D0 | 強調色／卡片底（配黑字）|
| NEON_VIOLET | #8B5CF6 | 強調色／圖表分塊 |
| NEON_ORANGE | #FF8A3D | 強調色／卡片底（配黑字，配白字對比僅 2.35:1，禁止）|
| NEON_YELLOW | #FFE045 | 圖表主色／大數字底（配黑字）|
| CARD_PINK | #C71FB0 | 卡片專用：比 NEON_PINK 加深，白字對比 4.94:1 |
| CARD_VIOLET | #6D28D9 | 卡片專用／整頁底：比 NEON_VIOLET 加深，白字對比 7.10:1 |

兩層色票是刻意設計，不是失誤：NEON_* 是裝飾強調色（icon、圖表分塊、細線、無文字疊加的色塊），可用原稿鮮豔值；只要色塊上要直接壓文字，一律改用 CARD_* 加深版，確保 G5 對比 ≥4.5:1（見〈四、對比驗收紀錄〉，不是只壓在 3:1 及格線）。

### 字體

```css
--font-cn:    'Microsoft YaHei UI', 'Noto Sans TC', 'PingFang TC', 'Heiti TC', sans-serif;
--font-title: 'Microsoft YaHei UI', 'Noto Serif TC', 'Songti TC', Georgia, serif;
--font-mono:  'Microsoft YaHei UI', 'SF Mono', Menlo, monospace;
```

G2 強制：三條字型堆疊全部以 'Microsoft YaHei UI' 起首（含 viewer chrome、含 mono 數字堆疊），無例外。
原稿主標用 Playfair Display 純西文襯線字體；中文版遵照本 skill 的 Yahei UI 強制規定（見 chinese-font.md），--font-title 改成「Yahei UI 起首、Noto Serif TC / Songti TC 其次」——在沒有安裝 Yahei UI 的機器（如 macOS 預覽）會 fallback 到中文襯線字體，保留原稿的「報告感」；在裝有 Yahei UI 的機器（多數 Windows）則主標會是 Yahei UI 的無襯線字重，這是遵守強制規定必然的取捨，不是 bug。

### 情緒

有權威感（研究報告）+ 有反叛感（screen-printing 塗鴉風格）。禁忌：不用溫和藍、不用商務灰、不用簡約無機感。

---

## 二、Layout Catalog

| ID | Name | 容量 | Best for | CSS class | Source |
|----|------|------|----------|-----------|--------|
| A | 封面 Hero | 主標 3 行 ×≤5 字/行 ＋ 副標 ≤14 字 ＋ pill ≤4 字（1 行） | 報告封面、系列開場 | .slide-A | p.1 |
| B | 書信內文頁 | 標題 ≤10 字 ＋ 內文 4 段 × 80–100 字（總計 ≤340 字）＋ 署名 1 組 | 執行摘要、高層引言、前言 | .slide-B | p.2 |
| C | 圓餅數據頁 | 標題 ≤10 字 ＋ 內文 2 段 × ≤120 字（總計 ≤240 字）＋ Donut 圖例 ≤6 項（每項標籤 ≤6 字）| 單一分類佔比、市場區隔 | .slide-C | p.4 |
| D | 五類色塊卡片 | 標題 2 行 ＋ 副標 ≤27 字（1 行）＋ 5 張卡，每卡：標題 ≤8 字 ＋ 內文 ≤44 字（2 行 × 22 字）| 分類介紹、人物誌總覽、Persona 地圖 | .slide-D | p.5 |
| E | 人物側寫詳細頁 | 標題 ≤6 字 ＋ 副標 ≤54 字（2 行）＋ 左欄摘要 ≤110 字（10 行 × 11 字，窄欄）＋ 右欄：3 組數據列（每列 label≤6字+數值）＋ 3-4 則特徵條列（每則 ≤15 字 × 2 行）| 單一 Persona 深度剖析、客群輪廓 | .slide-E | p.8 |
| F | 長條圖統計頁 | 副標題 ≤12 字 ＋ 內文 2 段 × ≤80 字（總計 ≤160 字）＋ 5 欄疊層長條圖（每欄類別名 ≤6 字；區塊占比 <12% 時省略內嵌數字，見〈設計備忘〉）| 跨分類比較、政策/行為交叉分析 | .slide-F | p.16 |
| G | 結尾服務頁 | 標題 ≤8 字 ＋ 導言 ≤50 字（1-2 行）＋ 3 條列（每則：標題 ≤8 字 ＋ 內文 ≤52 字，2 行 × 26 字）＋ CTA 1 組 ＋ checklist ≤5 項（每項 ≤20 字，1 行）| 服務介紹、CTA、關於我們 | .slide-G | p.26 |

### 容量換算依據（在 18pt 合規字級下量出，非照原稿英文字級）

| 版型 | 文字框 (px) | 字級 (px/pt) | 每行字數 | 行距 (px) | 可容行數 | 容量 |
|---|---|---|---|---|---|---|
| B 內文 | 682 寬 | 26px/19.5pt | 26 | 42.9 | ~13（扣段距）| ~338 字 |
| C 內文 | 682 寬 × 410 高 | 25px/18.75pt | 27 | 41.25 | 9 | ~240 字 |
| D 卡內文 | 536 寬 × 80 高 | 24px/18pt | 22 | 39.6 | 2 | 44 字/卡 |
| E 左欄摘要 | 280 寬 × 409 高（窄欄）| 24px/18pt | 11 | 39.6 | 10 | 110 字 |
| F 內文 | 682 寬 × 288 高 | 25px/18.75pt | 27 | 41.25 | 6（扣段距）| ~162 字 |
| G 條列內文 | 640 寬 | 24px/18pt | 26 | 37.2（1.55倍）| 2 | 52 字/則 |

兩個常見錯誤（已在本套排除）：①照 demo 現有字級量容量——本套字級已是 18pt 合規值，不是英文逆向殘留的 9–11pt，故上表數字可直接採用，不需再乘 (demo字級/18)² 校正。②用英文字數當中文字數——本套示範文字本身即為中文，字寬已用 24–26px（1em）實測。

---

## 三、When to Use This Template

- Audience：企業高層、HR / L&D 決策者、產業研究讀者
- Scenario：年度產業報告、白皮書、調研報告、思想領導內容（CEO 觀點、趨勢分析）
- Emotion/feel：權威但不古板——研究報告的正統感疊加螢光塗鴉的反叛感
- 適合：年度產業報告、白皮書、調研報告、「有權威感但又酷」的 B2B 內容
- 不適合：現場簡報（直式版面不利投影）、消費者端促銷、公部門（風格太前衛）

---

## 四、對比驗收紀錄（G5）

淺底／深底上「文字＋其下底色」全組合，用 template-entry-sop.md 內建公式驗證（WCAG 相對亮度法）：

| 組合 | 對比 | 判定 |
|---|---|---|
| 白字 on 黑底（封面）| 18.97:1 | 通過 |
| muted-dark on 黑底 | 7.80:1 | 通過 |
| 黑字 on 粉紅 pill（NEON_PINK）| 5.32:1 | 通過 |
| ink 內文 on 淺底（BG_LIGHT）| 14.88:1 | 通過 |
| muted-light 次要字 on 淺底 | 5.75:1 | 通過 |
| 白字 on CARD_PINK 卡片 | 4.94:1 | 通過 |
| 黑字 on NEON_LIME 卡片 | 16.72:1 | 通過 |
| 黑字 on NEON_CYAN 卡片 | 12.89:1 | 通過 |
| 白字 on CARD_VIOLET 卡片 | 7.10:1 | 通過 |
| 黑字 on NEON_ORANGE 卡片 | 8.44:1 | 通過 |
| 白字 on CARD_VIOLET 整頁底（版型 E）| 6.81:1 | 通過 |
| 淺紫字 #E9E2FF on CARD_VIOLET | 5.68:1 | 通過 |
| 黑字 on NEON_YELLOW（長條圖數字）| 15.08:1 | 通過 |
| 白字 on 深色長條分段 | 17.35:1 | 通過 |
| 黑字 on 白色長條分段 | 19.80:1 | 通過 |
| 白字 on NEON_ORANGE（未使用，僅記錄避雷）| 2.35:1 | 不通過，禁用此組合 |

全數 ≥4.5:1（AA 一般文字標準），無一組只壓在 3:1 及格線上。唯一不通過組合（白字 on 橙卡）本套沒有使用，特別記錄下來是給日後改色時避雷。

---

## 五、G4 人眼確認紀錄

7 張 render PNG 存於 sample-pages/render-*.png（外部版把 B–F 的示範文字與數字換成自編示意內容後，已重新 render 這 5 張），逐張確認：無文字疊字/疊圖、無爆框裁切、中文無怪異斷行、最小字級在「會議室中後排」標準下可讀。過程中抓到並修正 2 個真實排版問題：

1. 版型 A：拼貼色塊（.A-collage .blk）原本延伸到底部，與 .u-note 版權提示文字重疊 → 縮短色塊高度、統一底線、加不透明底色墊在文字後方。
2. 版型 F：內文段落原為長句，實際 render 時換行到 4 行，撞上下方固定座標的 .F-chart-title → 改寫為精簡雙段落（各 ≤2 行），確保與圖表標題有安全間距。

---

## 六、Assets — 無可抽素材

刻意不建 assets/ 資料夾（不抽素材），原因：原始 PDF 的視覺素材（3D 機械手攝影、封面拼貼合成、COO 真人頭像照）全部是 Section 品牌自有攝影／真人肖像，屬第三方版權與肖像權範圍，不適合抽出重複用在其他客戶的簡報上——那不是「可重用的設計元件」，是別人公司的品牌資產。

本套 HTML demo 改以純 CSS 幾何色塊模擬拼貼質感（.A-collage .blk）、inline SVG 抽象圖示模擬人物側寫 icon（.D-card .icon svg / .E-icon svg），兩者皆為本套自製、無版權疑慮，供未來套用時直接沿用或替換為客戶真實素材。

---

## 七、pptxgenjs Snippets

字級常數已套本 skill 的最小值（標題 ≥32pt、內文 ≥18pt、表格 ≥14pt）。HTML demo 的 px 是設計比例尺，不是 PPTX 的 pt——下面座標已換算回 inch／pt（換算：inch = px / 96，與 demo 的 96dpi 假設一致）。

```javascript
// ── FONT CONSTANTS（全部常數化，pptxgenjs 內文只准引用常數，禁止寫裸數字）──
const FONT_COVER_TITLE = 63;   // pt（88px design token）
const FONT_PAGE_TITLE  = 36;   // pt（48px）← minimum 32pt
const FONT_PERSONA_TITLE = 42; // pt（56px）
const FONT_SUBHEAD     = 22;   // pt（30px，F-eyebrow 級）
const FONT_BODY        = 20;   // pt（26-27px 內文）← minimum 18pt
const FONT_BODY_MIN    = 18;   // pt（24px，卡片內文／條列下限，不得再低）
const FONT_TABLE_CELL  = 15;   // pt（20px，僅供未來若加表格使用）← minimum 14pt
const FONT_NOTE        = 11;   // pt（15px，頁腳／版權註）
const FONT_EYEBROW     = 12;   // pt（16px，小標籤，頂到 exemption 上限）

const FONT_CN    = 'Microsoft YaHei UI';                 // 內文／全頁預設
const FONT_TITLE = 'Noto Serif TC';                       // 主標（PowerPoint 若無 Yahei UI 之外的 fallback，實務上仍以 FONT_CN 為主，此為可選的品牌強化字，需先確認目標機器已安裝）

// ── COLORS（十六進位不含 #，pptxgenjs 慣例）──
const COLORS = {
  BG_BLACK:   "0A0A0A",
  BG_LIGHT:   "EDEDF3",
  WHITE:      "FAFAFA",
  INK:        "1A1A1E",
  MUTED_DARK: "9CA3AF",
  MUTED_LIGHT:"5B5B66",

  NEON_PINK:  "E826D2",
  NEON_LIME:  "C5FF3A",
  NEON_CYAN:  "40E8D0",
  NEON_VIOLET:"8B5CF6",
  NEON_ORANGE:"FF8A3D",
  NEON_YELLOW:"FFE045",

  CARD_PINK:  "C71FB0",  // 卡片專用加深版（白字對比 4.94:1）
  CARD_VIOLET:"6D28D9",  // 卡片/整頁底加深版（白字對比 7.10:1）
};

import pptxgen from "pptxgenjs";
const pres = new pptxgen();
pres.defineLayout({ name: "A4P", width: 8.27, height: 11.69 });
pres.layout = "A4P";

// ── 共用頁腳（B/C/E/F/G 都用）──
function addFooter(slide, pageLabel, opts = {}) {
  const muted = opts.dark ? COLORS.MUTED_DARK : COLORS.MUTED_LIGHT;
  slide.addShape("line", { x: 0.58, y: 10.83, w: 7.11, h: 0, line: { color: muted, width: 0.5, transparency: 70 } });
  slide.addText("AI 熟練度報告", { x: 0.58, y: 10.9, w: 4, h: 0.3, fontSize: FONT_NOTE, color: muted, fontFace: FONT_CN, bold: true, charSpacing: 1 });
  slide.addText(pageLabel, { x: 6.61, y: 10.9, w: 1.08, h: 0.3, fontSize: FONT_NOTE, color: muted, fontFace: FONT_CN, bold: true, align: "right" });
}

// ── 版型 A：封面 Hero ──
function buildCoverSlide() {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_BLACK };
  s.addShape("roundRect", { x: 0.58, y: 0.58, w: 0.23, h: 0.23, rectRadius: 0.06, fill: { color: COLORS.NEON_LIME } });
  s.addText("範例研究院", { x: 0.9, y: 0.55, w: 3, h: 0.3, fontSize: FONT_EYEBROW, color: COLORS.WHITE, fontFace: FONT_CN, bold: true, charSpacing: 2 });
  s.addText([
    { text: "AI", options: { breakLine: true } },
    { text: "熟練度", options: { breakLine: true } },
    { text: "全解讀" },
  ], { x: 0.58, y: 1.75, w: 6.67, h: 4.6, fontSize: FONT_COVER_TITLE, color: COLORS.WHITE, fontFace: FONT_TITLE, bold: true, lineSpacingMultiple: 1.06 });
  s.addShape("line", { x: 0.58, y: 5.19, w: 0.94, h: 0, line: { color: COLORS.WHITE, width: 1.5, transparency: 50 } });
  s.addText("多數組織仍未準備好", { x: 0.58, y: 5.46, w: 3.2, h: 0.4, fontSize: FONT_BODY, color: COLORS.MUTED_DARK, fontFace: FONT_CN });
  s.addShape("roundRect", { x: 3.9, y: 5.44, w: 1.3, h: 0.44, rectRadius: 0.22, fill: { color: COLORS.NEON_PINK } });
  s.addText("導入 AI", { x: 3.9, y: 5.44, w: 1.3, h: 0.44, fontSize: FONT_BODY_MIN, color: COLORS.BG_BLACK, fontFace: FONT_CN, bold: true, align: "center", valign: "middle" });
  // 拼貼裝飾區：實案請置換品牌攝影素材，本 demo 用純色矩形示意（見 analysis.md 六、Assets）
  const blocks = [
    { x: 0.58, y: 7.0, w: 1.35, h: 2.7, color: COLORS.NEON_VIOLET, rot: -4 },
    { x: 2.14, y: 6.79, w: 1.35, h: 3.1, color: COLORS.NEON_LIME, rot: 3 },
    { x: 3.71, y: 7.42, w: 1.35, h: 2.4, color: COLORS.NEON_CYAN, rot: -2 },
    { x: 5.27, y: 7.0, w: 1.25, h: 2.9, color: COLORS.NEON_YELLOW, rot: 4 },
    { x: 6.48, y: 7.65, w: 1.21, h: 2.19, color: COLORS.NEON_ORANGE, rot: -3 },
  ];
  blocks.forEach(b => s.addShape("roundRect", { x: b.x, y: b.y, w: b.w, h: b.h, rectRadius: 0.1, fill: { color: b.color }, rotate: b.rot }));
  return s;
}

// ── 版型 B：書信內文頁 ──
function buildLetterSlide(paragraphs, signerName, signerRole) {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_LIGHT };
  s.addText("致讀者的一封信", { x: 0.58, y: 0.83, w: 7.1, h: 0.6, fontSize: FONT_PAGE_TITLE, color: COLORS.INK, fontFace: FONT_TITLE, bold: true, align: "center" });
  s.addText(paragraphs.map((p, i) => ({ text: p, options: { breakLine: true, paraSpaceAfter: 16 } })),
    { x: 0.58, y: 1.88, w: 7.1, h: 6.7, fontSize: FONT_BODY, color: COLORS.INK, fontFace: FONT_CN, lineSpacingMultiple: 1.65 });
  s.addShape("ellipse", { x: 0.58, y: 8.65, w: 0.77, h: 0.77, fill: { type: "gradient", stops: [{ color: COLORS.NEON_PINK, position: 0 }, { color: COLORS.NEON_YELLOW, position: 100 }] } });
  s.addText(signerName, { x: 1.5, y: 8.65, w: 4, h: 0.35, fontSize: FONT_BODY_MIN, color: COLORS.INK, fontFace: FONT_CN, bold: true });
  s.addText(signerRole, { x: 1.5, y: 9.0, w: 4, h: 0.35, fontSize: FONT_BODY_MIN, color: COLORS.MUTED_LIGHT, fontFace: FONT_CN });
  addFooter(s, "02");
  return s;
}

// ── 版型 C：圓餅數據頁 ──
function buildDonutSlide(title, paragraphs, segments /* [{label,value,color}] */) {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_LIGHT };
  s.addText(title, { x: 0.58, y: 0.58, w: 7.1, h: 0.6, fontSize: FONT_PAGE_TITLE, color: COLORS.INK, fontFace: FONT_TITLE, bold: true });
  s.addText(paragraphs.map(p => ({ text: p, options: { breakLine: true, paraSpaceAfter: 12 } })),
    { x: 0.58, y: 1.56, w: 7.1, h: 3.6, fontSize: FONT_BODY_MIN, color: COLORS.INK, fontFace: FONT_CN, lineSpacingMultiple: 1.65 });
  s.addChart(pres.ChartType.doughnut,
    [{ name: "AI 使用者分類", labels: segments.map(x => x.label), values: segments.map(x => x.value) }],
    {
      x: 0.58, y: 5.83, w: 2.92, h: 2.92,
      chartColors: segments.map(x => x.color),
      showLegend: false, showLabel: false, holeSize: 55,
    }
  );
  let ly = 5.83;
  segments.forEach(seg => {
    s.addShape("roundRect", { x: 3.75, y: ly + 0.05, w: 0.21, h: 0.21, rectRadius: 0.05, fill: { color: seg.color } });
    s.addText(seg.label, { x: 4.08, y: ly, w: 2.3, h: 0.32, fontSize: FONT_BODY_MIN, color: COLORS.INK, fontFace: FONT_CN, bold: true });
    s.addText(seg.value + "%", { x: 6.6, y: ly, w: 1.1, h: 0.32, fontSize: FONT_BODY_MIN, color: COLORS.MUTED_LIGHT, fontFace: FONT_CN, bold: true, align: "right" });
    ly += 0.52;
  });
  addFooter(s, "04");
  return s;
}

// ── 版型 D：五類色塊卡片 ──
function buildCardsSlide(title, intro, cards /* [{name,desc,bg,fg}] 5 筆 */) {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_LIGHT };
  s.addText(title, { x: 0.58, y: 0.5, w: 7.1, h: 0.85, fontSize: 33, color: COLORS.INK, fontFace: FONT_TITLE, bold: true, lineSpacingMultiple: 1.16 });
  s.addText(intro, { x: 0.58, y: 1.7, w: 7.1, h: 0.35, fontSize: FONT_BODY_MIN, color: COLORS.MUTED_LIGHT, fontFace: FONT_CN });
  let cy = 2.33;
  const CH = 1.56; // 卡片高
  cards.forEach(c => {
    s.addShape("roundRect", { x: 0.58, y: cy, w: 7.1, h: CH, rectRadius: 0.12, fill: { color: c.bg } });
    s.addShape("ellipse", { x: 0.77, y: cy + 0.17, w: 1.04, h: 1.04, fill: { color: c.fg, transparency: 88 } });
    s.addText(c.name, { x: 2.0, y: cy + 0.2, w: 4.6, h: 0.4, fontSize: FONT_BODY_MIN, color: c.fg, fontFace: FONT_CN, bold: true, charSpacing: 1 });
    s.addText(c.desc, { x: 2.0, y: cy + 0.62, w: 4.6, h: 0.8, fontSize: FONT_BODY_MIN, color: c.fg, fontFace: FONT_CN, lineSpacingMultiple: 1.65 });
    cy += CH + 0.15;
  });
  addFooter(s, "05");
  return s;
}

// ── 版型 E：人物側寫詳細頁（整頁彩底）──
function buildPersonaSlide(name, subLine, synopsis, whoText, abilityStats, toolStats, traits) {
  const s = pres.addSlide();
  s.background = { color: COLORS.CARD_VIOLET };
  s.addText(name, { x: 0.58, y: 0.67, w: 7.1, h: 0.75, fontSize: FONT_PERSONA_TITLE, color: COLORS.WHITE, fontFace: FONT_TITLE, bold: true });
  s.addText(subLine, { x: 0.58, y: 1.56, w: 7.1, h: 0.9, fontSize: FONT_BODY_MIN, color: "E9E2FF", fontFace: FONT_CN, lineSpacingMultiple: 1.65 });
  s.addShape("roundRect", { x: 0.58, y: 2.81, w: 2.92, h: 2.92, rectRadius: 0.25, fill: { color: COLORS.WHITE, transparency: 90 } });
  s.addText(synopsis.heading, { x: 0.58, y: 6.17, w: 2.92, h: 0.32, fontSize: FONT_BODY_MIN, color: COLORS.WHITE, fontFace: FONT_CN, bold: true });
  s.addText(synopsis.body, { x: 0.58, y: 6.55, w: 2.92, h: 3.3, fontSize: FONT_BODY_MIN, color: "E9E2FF", fontFace: FONT_CN, lineSpacingMultiple: 1.65 });

  let ry = 2.81; const RX = 3.92, RW = 3.77;
  s.addText("他們是誰", { x: RX, y: ry, w: RW, h: 0.3, fontSize: FONT_BODY_MIN, color: COLORS.WHITE, fontFace: FONT_CN, bold: true });
  s.addText(whoText, { x: RX, y: ry + 0.32, w: RW, h: 0.3, fontSize: FONT_BODY_MIN, color: "E9E2FF", fontFace: FONT_CN }); ry += 0.85;
  s.addText("能力落點（百分位）", { x: RX, y: ry, w: RW, h: 0.3, fontSize: FONT_BODY_MIN, color: COLORS.WHITE, fontFace: FONT_CN, bold: true }); ry += 0.36;
  abilityStats.forEach(st => { addStatBar(s, RX, ry, RW, st); ry += 0.35; });
  ry += 0.15;
  s.addText("常用工具", { x: RX, y: ry, w: RW, h: 0.3, fontSize: FONT_BODY_MIN, color: COLORS.WHITE, fontFace: FONT_CN, bold: true }); ry += 0.36;
  toolStats.forEach(st => { addStatBar(s, RX, ry, RW, st); ry += 0.35; });
  ry += 0.15;
  s.addText("關鍵特徵", { x: RX, y: ry, w: RW, h: 0.3, fontSize: FONT_BODY_MIN, color: COLORS.WHITE, fontFace: FONT_CN, bold: true }); ry += 0.36;
  traits.forEach(t => {
    s.addText([{ text: "— ", options: { color: COLORS.NEON_YELLOW } }, { text: t }],
      { x: RX, y: ry, w: RW, h: 0.6, fontSize: FONT_BODY_MIN, color: "E9E2FF", fontFace: FONT_CN, lineSpacingMultiple: 1.75 });
    ry += 0.62;
  });
  addFooter(s, "08", { dark: true });
  return s;
}
function addStatBar(s, x, y, w, st) {
  s.addText(st.label, { x, y, w: 1.35, h: 0.28, fontSize: FONT_BODY_MIN, color: COLORS.WHITE, fontFace: FONT_CN });
  s.addShape("roundRect", { x: x + 1.4, y: y + 0.06, w: 1.65, h: 0.14, rectRadius: 0.07, fill: { color: COLORS.WHITE, transparency: 82 } });
  s.addShape("roundRect", { x: x + 1.4, y: y + 0.06, w: 1.65 * (st.value / 100), h: 0.14, rectRadius: 0.07, fill: { color: COLORS.NEON_YELLOW } });
  s.addText(st.value + "%", { x: x + 3.1, y, w: 0.65, h: 0.28, fontSize: FONT_BODY_MIN, color: COLORS.WHITE, fontFace: FONT_CN, bold: true, align: "right" });
}

// ── 版型 F：長條圖統計頁（疊層長條，僅在區塊 ≥12% 時標數字）──
function buildBarChartSlide(subhead, paragraphs, legend, columns /* [{name, segs:[{label,value,color,textColor}]}] */) {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_LIGHT };
  s.addText(subhead, { x: 0.58, y: 0.58, w: 7.1, h: 0.4, fontSize: FONT_SUBHEAD, color: COLORS.INK, fontFace: FONT_CN, bold: true });
  s.addText(paragraphs.map(p => ({ text: p, options: { breakLine: true, paraSpaceAfter: 12 } })),
    { x: 0.58, y: 1.17, w: 7.1, h: 3.0, fontSize: FONT_BODY_MIN, color: COLORS.INK, fontFace: FONT_CN, lineSpacingMultiple: 1.65 });
  s.addText("各分類所屬公司的 AI 政策佔比", { x: 0.58, y: 4.17, w: 7.1, h: 0.3, fontSize: FONT_BODY_MIN, color: COLORS.MUTED_LIGHT, fontFace: FONT_CN, bold: true });
  let lx = 0.58;
  legend.forEach(l => {
    s.addShape("roundRect", { x: lx, y: 4.6, w: 0.19, h: 0.19, fill: { color: l.color } });
    s.addText(l.label, { x: lx + 0.24, y: 4.55, w: 1.3, h: 0.3, fontSize: FONT_BODY_MIN, color: COLORS.INK, fontFace: FONT_CN });
    lx += 1.55;
  });
  const BX = 0.58, BW = 7.1, GAP = 0.25, N = columns.length;
  const colW = (BW - GAP * (N - 1)) / N;
  const chartTop = 5.1, chartH = 3.96;
  columns.forEach((col, i) => {
    let segY = chartTop + chartH; // 由下往上疊
    col.segs.forEach(seg => {
      const segH = chartH * (seg.value / 100);
      segY -= segH;
      s.addShape("rect", { x: BX + i * (colW + GAP), y: segY, w: colW, h: segH, fill: { color: seg.color } });
      if (seg.value / 100 * chartH >= 0.42) { // ≈12% 以上才放得下 18pt 數字，否則省略（見 analysis.md 容量欄備忘）
        s.addText(seg.value + "%", { x: BX + i * (colW + GAP), y: segY, w: colW, h: segH, fontSize: FONT_BODY_MIN, color: seg.textColor, fontFace: FONT_CN, bold: true, align: "center", valign: "middle" });
      }
    });
    s.addText(col.name, { x: BX + i * (colW + GAP), y: chartTop + chartH + 0.15, w: colW, h: 0.3, fontSize: FONT_BODY_MIN, color: COLORS.INK, fontFace: FONT_CN, bold: true, align: "center" });
  });
  addFooter(s, "16");
  return s;
}

// ── 版型 G：結尾服務頁 ──
function buildClosingSlide(title, intro, items /* [{title,desc,color}] */, ctaLabel, ctaNote, checklist) {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_LIGHT };
  s.addText(title, { x: 0.58, y: 0.58, w: 7.1, h: 0.6, fontSize: FONT_PAGE_TITLE, color: COLORS.INK, fontFace: FONT_TITLE, bold: true });
  s.addText(intro, { x: 0.58, y: 1.38, w: 7.1, h: 0.7, fontSize: FONT_BODY_MIN, color: COLORS.INK, fontFace: FONT_CN, lineSpacingMultiple: 1.65 });
  s.addText("我們能提供的協助", { x: 0.58, y: 2.6, w: 7.1, h: 0.35, fontSize: 20, color: COLORS.INK, fontFace: FONT_CN, bold: true });
  let iy = 3.1;
  items.forEach(it => {
    s.addShape("roundRect", { x: 0.58, y: iy + 0.02, w: 0.29, h: 0.29, rectRadius: 0.08, fill: { color: it.color } });
    s.addText(it.title, { x: 1.02, y: iy, w: 6.6, h: 0.32, fontSize: FONT_BODY_MIN, color: COLORS.INK, fontFace: FONT_CN, bold: true });
    s.addText(it.desc, { x: 1.02, y: iy + 0.34, w: 6.6, h: 0.6, fontSize: FONT_BODY_MIN, color: COLORS.MUTED_LIGHT, fontFace: FONT_CN, lineSpacingMultiple: 1.55 });
    iy += 1.15;
  });
  s.addShape("roundRect", { x: 0.58, y: 8.23, w: 1.9, h: 0.5, rectRadius: 0.25, fill: { color: COLORS.CARD_PINK } });
  s.addText(ctaLabel, { x: 0.58, y: 8.23, w: 1.9, h: 0.5, fontSize: FONT_BODY_MIN, color: COLORS.WHITE, fontFace: FONT_CN, bold: true, align: "center", valign: "middle" });
  s.addText(ctaNote, { x: 2.65, y: 8.2, w: 3.5, h: 0.55, fontSize: FONT_BODY_MIN, color: COLORS.MUTED_LIGHT, fontFace: FONT_CN, lineSpacingMultiple: 1.3 });
  let chy = 9.13;
  checklist.forEach(c => {
    s.addShape("roundRect", { x: 0.58, y: chy, w: 0.25, h: 0.25, rectRadius: 0.06, fill: { color: COLORS.NEON_LIME } });
    s.addText(c, { x: 0.94, y: chy - 0.04, w: 6.7, h: 0.33, fontSize: FONT_BODY_MIN, color: COLORS.INK, fontFace: FONT_CN });
    chy += 0.42;
  });
  addFooter(s, "26");
  return s;
}

// ── 產出檔案 ──
pres.writeFile("section-ai-proficiency-report.pptx");
```

---

## 八、signature 視覺元素清單（v2.0）

1. 純黑底 + 螢光跳色矩形拼貼（封面）
2. 淺灰白底 + 深色 Serif 大標（內容頁）
3. Donut 圖表配大數字圖例（取代原始密集表格）
4. 五色跳色圓角卡片（Persona 總覽）
5. 整頁彩底人物側寫（單一 Persona 深潛）
6. 疊層長條圖 + 僅標示占比 ≥12% 的區塊（避免小數字擠爆）
7. pill 高亮（CTA、關鍵詞）

---

## 九、設計備忘（未來套用時的取捨提醒）

- 長條圖小區塊不強行標數字：占比 <12% 的疊層區塊，塞入 18pt 中文數字必定爆框或需要縮字違規，設計上直接省略內嵌標籤，數字改放圖例/正文說明。這是本套從「原稿英文 9-10pt 隨便塞」到「中文 18pt 合規」轉換過程中，唯一必須做「取捨」而非單純放大字級的地方。
- 人物頭像 / 3D 手勢一律用抽象替代：真的要做到「像原稿」，需要客戶自己的品牌攝影或另外採購圖庫，不要用本套內建的 CSS 幾何色塊 / SVG 圖示直接出客戶簡報（那是本套的「demo 佔位」，不是最終視覺）。
