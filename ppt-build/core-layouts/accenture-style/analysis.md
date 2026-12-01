# Accenture Style（企業研究報告風）— Design Language Analysis

> ⚠️ **非官方風格研究**：本套只是參考 Accenture 公開發布的年度科技趨勢報告的版面調性，自行重建的排版練習，與 Accenture 無任何合作或授權關係。不含其 Logo、專屬字體、照片或報告內容，商標屬原所有人。實際使用時請換上你自己的品牌元素（Logo、報告名稱、hashtag）。

**本套 1px = 0.75 pt（.slide 寬度 1280px；16:9 投影片 = 960pt 寬）**
→ demo HTML 的 `20px` = 15pt、`24px` = 18pt。內文要吃到 skill 規定的 ≥18pt，CSS 至少要寫 `24px`。
→ `:root` 已備 `--pt: 1.33333px`，可直接寫 `font-size: calc(18 * var(--pt))`。
→ 跨模板抄 CSS 前先看這行：換算率不同，數字不能直接搬。

⚠️ **本套 demo 的字級遠低於簡報可讀標準**：`.body-sm` 12px = **9pt**、`.label-sm` 9px = 6.75pt、
內文 inline 常見 11px = 8.25pt。這是白皮書 / 研究報告的密排調性，直接照抄會做出投影機上看不見的 PPT。
真的要拿來當簡報用 → 內文改 `24px`（18pt）起跳、標籤 `16px`（12pt）起跳，並同步縮減每頁字數。

> 參考來源：一份 20 頁、16:9 的企業研究報告 PDF（原始參考檔不隨外部版附上；下表「PDF頁」欄是原稿頁碼，若你自己有原始檔可對照）  
> Style: White paper / Research report — clean white + purple accent, editorial authority  
> Version: v1.0 / 2026-05-10

---

## 色彩系統

| Token | Hex | 用途 |
|-------|-----|------|
| `PURPLE` | `#7B2D8B` | 主色紫 — pullquote boxes, callout bgs, logo 位 |
| `PURPLE_DARK` | `#5A1F6E` | 深紫 for pressed state / border |
| `WHITE` | `#FFFFFF` | 主背景、pullquote 內文 |
| `BLACK` | `#1A1A1A` | 標題、正文 |
| `GRAY_LIGHT` | `#F4F4F4` | 淡底色 section divider |
| `GRAY_MID` | `#888888` | Footer text、章節標籤、page number |
| `GRAY_WAVE` | `rgba(0,0,0,0.06)` | 封面/背景紋理疊層 |

---

## 字體系統

| 角色 | 字體 | 備用 |
|------|------|------|
| Display heading | Graphik（原稿另用品牌專屬字體，外部取不到）| Helvetica Neue, Arial |
| Body | Graphik Regular | Helvetica Neue, Arial |
| Callout italic | Graphik Italic | Georgia Italic |
| Caption / Footer | Graphik Light | Arial |

---

## 版面規格

| 項目 | 值 |
|------|-----|
| 版面比例 | 16:9 橫式 |
| pptxgenjs layout | `LAYOUT_WIDE`（13.333 × 7.5 inch） |
| 安全邊距（左右） | 0.6 inch |
| 安全邊距（上） | 0.55 inch（header 區域）|
| 安全邊距（下） | 0.35 inch（footer 區域）|
| 主內容區 | 0.6–12.73 inch (x), 0.75–7.0 inch (y) |

---

## 簽名元素（Signature Elements）

1. **左下角 Logo 位** — 頁面左下角，紫色，尺寸約 0.35 × 0.35 inch（原稿放的是該品牌的箭頭符號；套用時換成你自己的公司 Logo，demo 以「LOGO」字樣佔位）
2. **章節 Header** — 左上 `報告名稱 年份 | 章節名稱`，灰色小字
3. **頁碼** — 右上角，灰色
4. **Purple pullquote box** — 全紫背景 box，白色大字引言，多種尺寸（全寬 / 半寬 / 1/3欄）
5. **Italic callout** — 斜體紫色大字（無背景），用於開篇/結語引言
6. **Gray wave texture** — 封面、分節頁的淡灰波浪漸層疊層
7. **Horizontal rule** — 1px 黑色 or 紫色分隔線，強調區塊邊界
8. **hashtag footer tag**（例：`#ResearchReport2024`）— 左下，GRAY_MID 小字

---

## 版型目錄（20 layouts，對應原稿 PDF 20 頁）

**「容量」欄怎麼讀**：該版型在**合規字級下**（內文 18pt）實際裝得下的**中文字數**，
用來判斷「這頁的內容量配不配得上這個版面」。
內容超過容量 → **拆頁，不要縮字級**（本套原稿正是靠縮到 6.8–9pt 才塞得下，不能照抄）。

<details><summary>容量怎麼量出來的（2026-08-11 實測基準）</summary>

`.slide` = 1280×720px，1px = 0.75pt → 內文 18pt = **24px**，中文行距 1.7 → **41px/行**。
左右安全邊距 56px → 內容寬 **1168px**。

```
每行字數 = floor(文字框寬px ÷ 24)      一個中文字 = 1em = 24px
可容行數 = floor(文字框高px ÷ 41)
容量     = 每行字數 × 可容行數
```

文字框寬取自 demo 的實際 CSS（例：版型 E 左欄 `width:610px` → 610÷24 = 每行 25 字）。

🔴 **本套是全庫最「吃不下中文」的模板**：原稿是英文密排研究報告，body 只有 9pt。
換算成 18pt 中文後，容量剩下原稿的約 **(9÷18)² = 1/4**。挑它做中文簡報前先確認字量。
</details>

| 版型 | 代號 | PDF頁 | 容量（N 條 × N 字）| 說明 |
|------|------|-------|------------------|------|
| Cover | A | 1 | 主標 ≤14 字（2 行）＋ 副標 ≤46 字 | 全幅紫色 + 波紋紋理，大白字主標題，副標 + 出版年份，左下 Logo 位（放你自己的公司 Logo） |
| Foreword / Exec Letter | B | 2 | **3–4 段 × 100 字（合計 ≤400 字）← 本套最大內文頁**（右欄 888px 寬）| 左欄：頭像 + 簽名 + 職稱；右欄：大段 body text，黑底白字引言塊 |
| Table of Contents | C | 3 | 4–5 條 ×（章名 ≤20 字 ＋ 說明 ≤40 字）｜超過 5 條列高不足 | 章節編號左側紫色大字，章節名稱右邊，頁碼右對齊，底部 purple bar |
| Section Intro | D | 4 | 章名 ≤14 字 × 2 行 ＋ 導言 ≤100 字（左欄 620px）| 章節大標題（黑色超大）+ 短副標 + 右側半幅圖片，purple accent line |
| Body + Purple Pullquote 2-col | E | 5 | 左 3 段 × 65 字（≤200 字，欄寬 610px→每行 25 字）＋ 右金句 ≤40 字 | 左欄：body text + 黑色小標；右欄：紫色 pullquote box（白字大引言）|
| Body + Photo + Quote | F | 6 | 3 條 × 60 字（3 欄各 368px）＋ 圖上金句 ≤30 字 | 上半：body text 3欄；下半：跨欄照片 + 紫色 italic callout 疊層 |
| Data Split + Chart | G | 7 | 1 組大數字 ＋ 說明 ≤150 字（左欄 520px）＋ 圖表 ≤5 條 × 8 字標籤 | 左欄：大數字 stat + body；右欄：條形圖 / 資料視覺化 + 說明 |
| Photo + Pullquote Overlay | H | 8 | 金句 ≤50 字 ＋ 出處 1 行（box 560px，扣 padding 464px）| 全幅出血照片為底，左側紫色半透明 pullquote box 疊層 |
| Photo Top + 3-col Body | I | 9 | 3 條 × 70 字（下半高 335px）| 上半全幅照片；下半 3 欄 body text，每欄有小標 + 正文 |
| Multi-section + Photo | J | 10 | 2–3 條 ×（標題 ≤16 字 ＋ 內文 ≤60 字）（左欄 580px）| 左：2–3 個文字區塊（編號 + 小標 + body）；右：大幅照片 |
| Staggered Pullquotes | K | 11 | 4 條金句：大格 ≤50 字 × 2、小格 ≤30 字 × 2 | 交錯排列的紫色 pullquote box（大中小尺寸），無照片，純排版衝擊 |
| Split Photo + Body | L | 12 | 標題 ≤14 字 ＋ 內文 ≤180 字（3 段，右欄 560px）| 左半幅照片（出血到邊）；右半幅：標題 + body text + 紫色 accent |
| Section Divider | M | 13 | 章名 ≤10 字 ＋ 說明 ≤40 字 | 全幅紫色背景，章節編號（白色超大）+ 章節名稱，波浪紋理 |
| Timeline 3-row | N | 14 | **3 列 × 4 節點 ×（年份 ＋ ≤10 字）← 本套最緊的版面** | 橫向時間軸 3 行，每行：年份節點 + 事件標題 + 說明，左側固定標籤 |
| Big Picture / Infographic | O | 15 | 1 張圖 ＋ ≤6 個標註 × ≤11 字（標註框 280px）| 中央大圖（流程圖/概念圖）+ 周圍短說明 labels，最小文字量 |
| Body + Pullquote Right | P | 16 | **左 4 段 × 80 字（≤340 字，欄寬 740px→每行 30 字）** ＋ 右金句 ≤50 字 | 左 2/3：body text（多段）；右 1/3：紫色 pullquote box 垂直居中 |
| Photo + Body 3-col | Q | 17 | 2 條 ×（標題 ≤14 字 ＋ 內文 ≤120 字）（2 欄各 368px）| 左側照片（1/3 寬）；右側 2 欄 body text，chapter header 貫穿頂部 |
| Photo Split + Pullquote | R | 18 | 金句 ≤40 字 ＋ 2 條 × 90 字 ＋ 1 組數據 | 上半：左圖右 pullquote；下半：body text 2欄 + 數據 callout |
| Photo + Body Right | S | 19 | 標題 ≤12 字 ＋ 內文 ≤150 字（右欄 440px→每行 15 字）| 左 2/3：照片出血；右 1/3：白底，標題 + body + 小 logo |
| Pullquote 4-col + SubSection | T | 20 | 金句 ≤60 字 ＋ 4 條 × 80 字（4 欄各 268px→每行 11 字）| 頂部大 italic pullquote（紫色）；下方 4欄結語文字區塊，back cover 資訊 |

**挑版型的快速判準**：
- 長敘事 300–400 字 → B 前言頁／P 左欄（唯二裝得下的）
- 150–200 字 + 要有金句對照 → E 雙欄 pullquote
- 條列 3 條 × 60–70 字 → F／I 三欄
- ⚠️ N 時間軸每節點只容 **10 字**（節點間距 264px），左側列名欄 110px 在 18pt 下只容 4 字——
  要放中文說明必須加寬列名欄或改用其他版型
- ⚠️ O 大圖頁標註 ≤11 字，是刻意的「最小文字量」版面，別拿來塞說明

---

## pptxgenjs 常用座標（13.333 × 7.5 inch）

```js
// Header 章節標籤
{ x: 0.6, y: 0.15, w: 10, h: 0.3, fontSize: 9, color: '888888' }

// 頁碼（右上）
{ x: 12.5, y: 0.15, w: 0.7, h: 0.3, fontSize: 9, color: '888888', align: 'right' }

// Logo 位（左下，放你自己的公司 Logo）
{ x: 0.35, y: 7.0, w: 0.35, h: 0.35, color: '7B2D8B' }

// Purple pullquote box（半寬）
{ x: 6.8, y: 0.75, w: 6.2, h: 6.0, fill: { color: '7B2D8B' } }
// 內文白字
{ x: 7.1, y: 1.5, w: 5.6, h: 4.5, fontSize: 24, color: 'FFFFFF', italic: true }

// 左欄 body（2/3寬）
{ x: 0.6, y: 0.75, w: 8.5, h: 6.0, fontSize: 12, color: '1A1A1A' }

// 右欄 body（1/3寬）
{ x: 9.4, y: 0.75, w: 3.5, h: 6.0, fontSize: 12, color: '1A1A1A' }
```

---

## 調性 / 使用情境

| 面向 | 說明 |
|------|------|
| 調性 | 權威、研究型、企業旗艦報告 |
| 受眾 | C-suite、企業數位轉型決策者 |
| 場景 | 年度研究報告、白皮書、高階提案 |
| 優勢 | 視覺衝擊（紫白對比）+ 內容密度高，適合長篇幅 |
| 版面特性 | 照片大量使用 + pullquote 打斷閱讀節奏，適合 storytelling 型簡報 |
