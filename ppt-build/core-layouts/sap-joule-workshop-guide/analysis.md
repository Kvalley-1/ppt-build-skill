# SAP Joule Workshop Guide 風 — 設計指引

> ⚠️ **非官方風格研究**：本套只參考公開工作坊手冊的版面風格（漸層字、六邊形、緞帶、配色）自行重做，與 SAP 無任何合作或授權關係。不含 SAP 商標、logo、人像照或原始素材；demo 的示範文字（流程、工作坊形式、練習與教練指引）都是自編的範例內容，沒有沿用原手冊的方法論或練習原文。套用時請換成你自己的品牌標示。

> **改版說明**：本套已套用完整 Template Entry SOP（8-step + G1-G5 排版驗收五關，見 `../../template-entry-sop.md`），
> 從 `📄 analysis only`（僅有本檔，`template-html/`、`sample-pages/`、`assets/` 全空）升級為 `✅ 完整`。
> 舊版（v1.0，僅有色票/字體/pptxgenjs 片段、無 HTML demo、無驗收）保留在文末〈原版〉區，不刪、不覆蓋。

**風格來源**：SAP Joule Agent Design Workshop 引導手冊（公開 PDF，94 頁；僅作風格參考，原始參考檔不隨外部版附上。下表 Source 欄的 P 頁碼指原手冊頁碼，若你自己有原始檔可對照）
**調性**：企業級淨白 + 紫藍漸層 + 六邊形蜂巢 + 國際品牌級精緻
**適用**：工作坊引導手冊、企業培訓教材、高端 B2B 產品說明
**Slide size**：16:9（1280×720px HTML demo；pptxgenjs 輸出 13.333×7.5in = 960×540pt）
**px→pt 換算**：`.slide` 寬 1280px = 960pt → **1px = 0.75pt**；反向 `1pt = 1.33333px`；`1in = 96px`（HTML px 直接除以 96 即 pptxgenjs 用的英吋座標）
**排版驗收**：✅ G1–G5 全過（詳見〈排版驗收紀錄〉節）

---

## Design Language

| 項目 | 內容 |
|---|---|
| **色票** | `--bg-top:#F0F7FF` `--bg-bottom:#E8F3FF`（淡藍漸層底）／`--ink-purple:#1B1464`／`--link-blue:#2D7FF9`（漸層字左右兩端）／`--accent-violet:#7B4EF5`（強調色、六邊形圖示）／`--body-ink:#30334E`（內文）／`--muted:#6E7194`（次要文字）／`--cover-a:#241154→--cover-b:#33208C→--cover-c:#4A2FB0`（封面深紫漸層）／`--ribbon-magenta:#C6007E`（選用緞帶）／`--ribbon-purple:#4B2FAE`（教練專用緞帶）／`--statement-teal:#0F3D3D`（大字宣言主色）|
| **字體** | 全頁一律 `'Microsoft YaHei UI', 'PingFang TC', 'Noto Sans TC', sans-serif`（G2 強制，源設計的 SAP「72」/ Inter 顯示字已收斂為單一中文堆疊，中文示範下不再需要拉丁顯示字） |
| **Signature 視覺元素** | ① 紫→藍漸層字（標題）② 六邊形蜂巢卡 ③ 左上角三角旗標裝飾 ④ 右上角旋轉緞帶（選用／教練專用）⑤ 紫色 sparkle 鑽石點綴 ⑥ 淡藍漸層底（非深色頁一律用） |
| **情緒** | 專業、現代、國際級、親切（活動頁的手把手指示語氣） |
| **禁忌** | 不用卡通、不用螢光色、不用俗氣字體；封面深紫底之外，其餘頁面一律淨白/淡藍底 |

---

## Layout Catalog

| ID | Name | 容量（18pt 合規基準下量測）| Best for | CSS class | Source |
|----|------|------------------------|----------|-----------|--------|
| L1 | 封面 Cover | 主標 ≤10 字×2 行 + 副標 ≤12 字 + 版本/日期各 ≤10 字 | 手冊開場、對外交付封面 | `.slide-cover` | P1 |
| L2 | 章節扉頁 Section | 主標 ≤8 字×2 行（大字，無容量壓力）| 章節轉場、段落分隔 | `.slide-section` | P3 |
| L3 | 目錄 TOC | 5 列 ×（標題 ≤14 字 + 副標 ≤20 字，皆單行）| 手冊/簡報開場總覽 | `.slide-toc` | P2 |
| L4 | 五階段流程 Process | 2 欄引言各 ≤70 字 + 5 個階段標籤 ≤4 字 + 階段描述各 ≤16 字 | 方法論/流程總覽 | `.slide-process` | P4–5 |
| L5 | 六邊形四宮格 Hexagon | 4 張卡，每張標題 ≤6 字×2 行 + 內文 ≤20 字 | 並列 3-4 個方案/形式比較 | `.slide-hexagon` | P20 |
| L6 | 練習頁 Activity | 左側：標題 ≤8 字×2 行 + 3 條指示各 ≤18 字（2 行內）；右側白卡：3×3 範本格線（示意用小字，非正式內文）| 工作坊逐步練習、學員任務說明 | `.slide-activity` | P30, P80 |
| L7 | 教練指引 Coach | 左欄：標題 ≤10 字×2 行 + 步驟 A/B（可擴充 C/D），每步驟 ≤63 字；右欄：提醒 2 條，每條 ≤50 字 | 教練/講師專用操作說明（雙欄對照） | `.slide-coach` | P60 |
| L8 | 大字宣言 Statement | 主張 ≤8 字×3 行 + 輔助說明 ≤60 字 | 章節開場的情感衝擊句、痛點陳述 | `.slide-statement` | P45 |

**量法**（依 SOP 公式，18pt/24px 合規字級下量測，不是照 demo 現有字級）：
```
每行字數 = floor(文字框寬px ÷ 字級px)
行距     = 字級px × 1.65（--lh-body）或 ×1.75（--lh-bullet，條列用）
可容行數 = floor(文字框高px ÷ 行距)
容量     = 每行字數 × 可容行數
```
以 L6 左側指示為例：框寬 280px、24px 字級 → 每行 11 字；2 行上限（避免排版擠壓側欄）→ 單條 ≤22 字，取安全值 18 字。

---

## When to Use This Template

- **Audience**：企業內訓學員、工作坊引導師/教練、高端 B2B 客戶（尤其國際客戶場合）
- **Scenario**：AI/創新/數位轉型主題的引導手冊、工作坊教材、產品說明會
- **Emotion/feel**：專業、國際級、親切（活動頁用第二人稱指示語氣，教練頁用雙欄「學員看不到、教練看得到」的資訊分層）
- ✅ 適合：企業級工作坊教材、高端 SaaS 產品說明、AI/創新主題、需要「專業但不死板」平衡感的客戶
- ❌ 不適合：消費性快消品、促銷導向、政府標案（六邊形+漸層視覺偏前衛）

---

## 排版驗收紀錄（G1–G5）

| 關卡 | 結果 | 說明 |
|---|---|---|
| **G1** 字級下限 | ✅ PASS | `:root` 已宣告 `--slide-w:1280px` / `--px-per-pt:0.75`；全檔 font-size 僅用 px（無 clamp/%/vw/em）；內文最小 24px=18pt（下限）；標題最小 44px=33pt（>32pt 下限）；表格無（本套無表格版型）；裝飾性小字（版權/緞帶/eyebrow/範本卡示意文字）皆掛 `u-note`/`u-eyebrow`/`u-pagenum` class 且 ≤16px=12pt |
| **G2** 字型堆疊 | ✅ PASS | 全檔（含 `#viewer` 檢視器外殼）font-family 皆以 `'Microsoft YaHei UI'` 起首，無例外 |
| **G3** 中文示範文字 | ✅ PASS | 全檔可見中日韓字遠超過 300 字下限（8 個版型皆有實質中文內文，無 0 中文版型）|
| **G4** render + 人眼確認 | ✅ PASS | `sample-pages/render-{cover,section,toc,process,hexagon,activity,coach,statement}.png` 8 張皆已 render 並逐張人眼確認（外部版已用去品牌後的 demo 重新 render；L4–L8 換成自編示範文字後再 render 一次）；**過程中抓到並修正 2 個真實排版 bug**：① TOC 第 5 列原本被 `.slide{overflow:hidden}` 裁掉（row 間距過大）→ 壓縮 row padding/line-height 後 5 列全部可見；② Activity 側欄第 3 條指示原本溢出投影片底部 → 縮短條列文字至 2 行內 + 收緊間距後完全容下。修正後重新 render 確認乾淨 |
| **G5** 對比 ≥3:1 | ✅ PASS | 見下方對比表，全部 ≥3.5:1（多數 >10:1）|

### G5 對比明細
| 前景 | 背景 | 比例 | 用途 |
|---|---|---|---|
| `#1B1464` INK_PURPLE | `#F0F7FF` BG_TOP | 14.62:1 | 標題 |
| `#30334E` BODY | `#F0F7FF` BG_TOP | 11.38:1 | 內文 |
| `#6E7194` MUTED | `#F0F7FF` BG_TOP | 4.37:1 | 次要文字/副標 |
| `#7B4EF5` ACCENT_VIOLET | `#F0F7FF` BG_TOP | 4.58:1 | 強調色（僅用於 ≥24pt 大字） |
| `#2D7FF9` LINK_BLUE | `#F0F7FF` BG_TOP | 3.53:1 | 漸層字右端（僅用於 ≥32pt 標題，未用於內文）|
| `#FFFFFF` | `#4B2FAE` 教練緞帶 | 9.06:1 | 緞帶文字 |
| `#FFFFFF` | `#C6007E` 選用緞帶 | 5.67:1 | 緞帶文字 |
| `#FFFFFF` | 封面深紫漸層 | 14.69:1 | 封面標題 |
| `#C8B8F2` | 封面深紫漸層 | 8.11:1 | 封面副標/版本日期 |
| `#0F3D3D` | `#F0F7FF` BG_TOP | 11.08:1 | 大字宣言主色 |

---

## assets/ 說明

本套風格來源為 SAP 官方工作坊手冊，封面人像照、SAP/AppHaus logo **為 SAP 版權素材，不可重製散布，未抽取，本套也不含任何此類素材**。
可重用的是純幾何裝飾元素（非受版權保護的形狀），已重繪為向量 SVG 存入 `assets/`：

| 檔案 | 用途 |
|---|---|
| `icon-sparkle.svg` | 紫色四角 sparkle 鑽石點綴（封面、六邊形圖示、大字宣言徽章） |
| `icon-corner-flag.svg` | 左上角三角旗標裝飾（章節扉頁、目錄、六邊形頁、大字宣言頁） |
| `bg-hexagon-tint.svg` | 淡色六邊形外框動機（可作背景重複紋理） |
| `bg-network-mesh.svg` | 紫色網格連線裝飾（大字宣言頁右側視覺） |

封面照片區在 demo 中以「建議置入情境人物照」虛線佔位框呈現（見 `.photo-slot`），使用者套用本模板時自行置換為真人商務照。

---

## pptxgenjs Snippets

> 座標單位＝英吋（in）＝ HTML px ÷ 96。字級單位＝pt＝HTML px × 0.75。
> **字級常數已套本 skill 的最小值**（標題 ≥32pt、內文 ≥18pt）；HTML demo 的 px 是設計比例，不是 PPTX pt，兩者不可直接互抄數字。

```javascript
// ── FONT CONSTANTS（頂端宣告，全腳本只准引用常數）──
const FONT_COVER_TITLE = 39;   // pt（52px×0.75；封面主標可到 39-44pt）
const FONT_SECTION     = 57;   // pt（章節扉頁大標，76px×0.75）
const FONT_SLIDE_TITLE = 33;   // pt（一般內頁標題，44px×0.75；下限 32pt）
const FONT_CONTENT     = 18;   // pt（內文/條列下限，24px×0.75）
const FONT_LEAD        = 20;   // pt（強調內文/指示句，26px×0.75）
const FONT_NOTE        = 12;   // pt（裝飾性 eyebrow/版權/範本示意，16px×0.75，僅限非必要資訊）
const FONT_CN = 'Microsoft YaHei UI';

const COLORS = {
  BG_TOP: 'F0F7FF', BG_BOTTOM: 'E8F3FF',
  INK_PURPLE: '1B1464', LINK_BLUE: '2D7FF9', ACCENT_VIOLET: '7B4EF5',
  BODY: '30334E', MUTED: '6E7194', WHITE: 'FFFFFF', HEX_TINT: 'D8E6F7',
  COVER_A: '241154', COVER_B: '33208C', COVER_C: '4A2FB0',
  RIBBON_PURPLE: '4B2FAE', RIBBON_MAGENTA: 'C6007E', STATEMENT_TEAL: '0F3D3D',
};

// pptxgenjs 不支援文字漸層。替代方案：
//   A) 漸層標題做成 PNG 再插入（最忠於原設計）
//   B) 拆成多個 addText，每段給不同單色（深→淺模擬漸層，本套 demo 用此邏輯的單色簡化版）
//   C) 用純 INK_PURPLE 單色（最保守，最少出錯）

// ══ L1 封面 Cover ══
function addCoverSlide(pres, {title1, title2, subtitle, version, date}) {
  const s = pres.addSlide();
  s.background = { color: COLORS.COVER_B }; // 或用漸層圖片 cover-gradient.png 取代單色
  s.addText('品牌 LOGO', { x:0.33, y:0.29, w:1.2, h:0.35, fontSize:FONT_NOTE, color:COLORS.WHITE,
    fontFace:FONT_CN, bold:true, fill:{color:'FFFFFF', transparency:88} });
  s.addText('夥伴 LOGO', { x:11.8, y:0.29, w:1.2, h:0.35, fontSize:FONT_NOTE, color:COLORS.WHITE,
    fontFace:FONT_CN, bold:true, align:'right' });
  s.addText(title1, { x:0.56, y:2.35, w:5.0, h:0.7, fontSize:FONT_COVER_TITLE, color:COLORS.WHITE,
    fontFace:FONT_CN, bold:true });
  s.addText(title2, { x:0.56, y:2.95, w:5.0, h:0.7, fontSize:FONT_COVER_TITLE, color:COLORS.WHITE,
    fontFace:FONT_CN, bold:true });
  s.addText(subtitle, { x:0.56, y:3.85, w:5.0, h:0.35, fontSize:FONT_LEAD, color:'D9CCF5', fontFace:FONT_CN });
  s.addText(version, { x:0.56, y:6.1, w:2.0, h:0.3, fontSize:FONT_NOTE, color:COLORS.WHITE, fontFace:FONT_CN, bold:true });
  s.addText(date,    { x:0.56, y:6.4, w:2.0, h:0.3, fontSize:FONT_NOTE, color:'C8B8F2', fontFace:FONT_CN });
  // 右側照片：x=8.1 y=0.67 w=4.5 h=6.0（實際套用時置換真人商務照）
  s.addImage({ path:'photo.jpg', x:8.1, y:0.67, w:4.5, h:6.0 });
  s.addText('© 2026 範例公司 版權所有｜機密文件',  // 換成你的公司名
    { x:7.0, y:7.2, w:6.0, h:0.25, fontSize:FONT_NOTE, color:'C8B8F2', fontFace:FONT_CN, align:'right' });
}

// ══ L2 章節扉頁 Section ══
function addSectionSlide(pres, {num, line1, line2}) {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_TOP };
  s.addText(num, { x:0, y:1.56, w:13.333, h:1.0, fontSize:112, color:COLORS.HEX_TINT, align:'center',
    fontFace:FONT_CN, bold:true });
  s.addShape('line', { x:6.2, y:3.35, w:0.9, h:0, line:{color:'D6DCF0', width:1.5} });
  s.addText(line1, { x:0, y:3.6, w:13.333, h:1.0, fontSize:FONT_SECTION, color:COLORS.INK_PURPLE,
    align:'center', fontFace:FONT_CN, bold:true });
  s.addText(line2, { x:0, y:4.7, w:13.333, h:1.0, fontSize:FONT_SECTION, color:COLORS.LINK_BLUE,
    align:'center', fontFace:FONT_CN, bold:true });
}

// ══ L3 目錄 TOC ══
function addTocSlide(pres, title, rows /* [{n,title,sub}] × 5 */) {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_TOP };
  s.addText(title, { x:0, y:0.48, w:13.333, h:0.7, fontSize:36, color:COLORS.INK_PURPLE,
    align:'center', fontFace:FONT_CN, bold:true });
  let y = 1.52;
  rows.forEach(r => {
    s.addText(String(r.n), { x:0.83, y, w:0.73, h:0.96, fontSize:33, color:COLORS.ACCENT_VIOLET,
      align:'center', fontFace:FONT_CN, bold:true });
    s.addText(r.title, { x:1.85, y:y+0.02, w:10.5, h:0.4, fontSize:21, color:COLORS.INK_PURPLE,
      fontFace:FONT_CN, bold:true });
    s.addText(r.sub,   { x:1.85, y:y+0.42, w:10.5, h:0.4, fontSize:FONT_CONTENT, color:COLORS.MUTED, fontFace:FONT_CN });
    y += 0.96;
  });
}

// ══ L4 五階段流程 Process ══
function addProcessSlide(pres, {title, sub, introL, introR, phases /* [{name,desc}]×5 */}) {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_TOP };
  s.addText(title, { x:0, y:0.42, w:13.333, h:0.55, fontSize:FONT_SLIDE_TITLE, color:COLORS.INK_PURPLE,
    align:'center', fontFace:FONT_CN, bold:true });
  s.addText(sub, { x:0, y:0.92, w:13.333, h:0.35, fontSize:FONT_CONTENT, color:COLORS.BODY, align:'center', fontFace:FONT_CN });
  s.addText(introL, { x:0.58, y:1.77, w:5.9, h:1.1, fontSize:FONT_CONTENT, color:COLORS.BODY, fontFace:FONT_CN, lineSpacingMultiple:1.65 });
  s.addText(introR, { x:6.83, y:1.77, w:5.9, h:1.1, fontSize:FONT_CONTENT, color:COLORS.BODY, fontFace:FONT_CN, lineSpacingMultiple:1.65 });
  // S 曲線：用 addShape('line',...) 疊多段 curve，或預繪 s-curve.png 插入 x:0.63 y:3.13 w:12.08 h:2.19
  const xs = [1.04, 3.35, 6.14, 8.94, 11.46];
  phases.forEach((p, i) => {
    s.addText(p.name, { x:xs[i]-0.9, y: i%2? 3.4:4.05, w:1.98, h:0.45, fontSize:FONT_LEAD,
      color:COLORS.INK_PURPLE, bold:true, align:'center', fontFace:FONT_CN });
    s.addText(p.desc, { x:xs[i]-1.05, y: i%2? 5.7:4.85, w:2.2, h:0.9, fontSize:FONT_CONTENT,
      color:COLORS.MUTED, align:'center', fontFace:FONT_CN, lineSpacingMultiple:1.65 });
  });
}

// ══ L5 六邊形四宮格 Hexagon ══
function addHexagonSlide(pres, {title, sub, cards /* [{title,desc}]×4 */}) {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_TOP };
  s.addText(title, { x:0, y:0.46, w:13.333, h:0.6, fontSize:FONT_SLIDE_TITLE, color:COLORS.INK_PURPLE,
    align:'center', fontFace:FONT_CN, bold:true });
  s.addText(sub, { x:0, y:1.03, w:13.333, h:0.35, fontSize:FONT_CONTENT, color:COLORS.BODY, align:'center', fontFace:FONT_CN });
  const CW = 2.65, GAP = 0.375, X0 = 0.63;
  cards.forEach((c, i) => {
    const x = X0 + i * (CW + GAP);
    s.addShape('hexagon', { x, y:2.08, w:CW, h:2.29, fill:{color:'FFFFFF'}, line:{color:'DCE6F5', width:1} });
    s.addShape('ellipse', { x:x+CW/2-0.4, y:2.75, w:0.8, h:0.8, fill:{color:COLORS.ACCENT_VIOLET} });
    s.addText(c.title, { x, y:4.6, w:CW, h:0.65, fontSize:FONT_LEAD, color:COLORS.ACCENT_VIOLET,
      bold:true, align:'center', fontFace:FONT_CN, lineSpacingMultiple:1.35 });
    s.addText(c.desc, { x, y:5.25, w:CW, h:1.2, fontSize:FONT_CONTENT, color:COLORS.BODY,
      align:'center', fontFace:FONT_CN, lineSpacingMultiple:1.65 });
  });
}

// ══ L6 練習頁 Activity ══
function addActivitySlide(pres, {ribbon, num, title1, title2, time, group, instr, bullets /* ≤3 條 */, cardTitle}) {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_TOP };
  if (ribbon) s.addText(ribbon, { x:10.8, y:0.55, w:2.0, h:0.35, fontSize:FONT_NOTE, color:COLORS.WHITE,
    fill:{color:COLORS.RIBBON_MAGENTA}, align:'center', rotate:45, fontFace:FONT_CN, bold:true });
  s.addText(num, { x:0.46, y:0.46, w:2.0, h:0.5, fontSize:27, color:COLORS.LINK_BLUE, bold:true, fontFace:FONT_CN });
  s.addText(title1, { x:0.46, y:0.98, w:3.2, h:0.5, fontSize:FONT_SLIDE_TITLE, color:COLORS.INK_PURPLE, bold:true, fontFace:FONT_CN });
  s.addText(title2, { x:0.46, y:1.5, w:3.2, h:0.5, fontSize:FONT_SLIDE_TITLE, color:COLORS.INK_PURPLE, bold:true, fontFace:FONT_CN });
  s.addText(`● ${time}     ● ${group}`, { x:0.46, y:2.15, w:3.2, h:0.35, fontSize:FONT_CONTENT, color:COLORS.BODY, fontFace:FONT_CN });
  s.addText(instr, { x:0.46, y:2.6, w:3.4, h:0.55, fontSize:FONT_LEAD, color:COLORS.BODY, bold:true, fontFace:FONT_CN, lineSpacingMultiple:1.3 });
  let y = 3.3;
  bullets.slice(0,3).forEach(b => {
    s.addText('• ' + b, { x:0.46, y, w:3.4, h:0.65, fontSize:FONT_CONTENT, color:COLORS.BODY, fontFace:FONT_CN, lineSpacingMultiple:1.75 });
    y += 0.68;
  });
  // 右側白卡（範本預覽區）
  s.addShape('roundRect', { x:4.46, y:0.58, w:8.46, h:6.33, rectRadius:0.1,
    fill:{color:'FFFFFF'}, line:{color:COLORS.INK_PURPLE, width:1.5} });
  s.addText(cardTitle, { x:4.8, y:0.85, w:6, h:0.4, fontSize:FONT_LEAD, color:COLORS.BODY, bold:true, fontFace:FONT_CN });
  // 卡內 3×3 便利貼格線另用迴圈 addShape('rect',...) + addText(fontSize:FONT_NOTE) 逐格填入
}

// ══ L7 教練指引 Coach ══
function addCoachSlide(pres, {eyebrow, title1, title2, steps /* [{letter,text}] */, tips /* string[] */}) {
  const s = pres.addSlide();
  s.background = { color: COLORS.WHITE };
  s.addShape('rect', { x:6.67, y:0, w:6.67, h:7.5, fill:{color:COLORS.BG_TOP} }); // 右欄底色
  s.addText('教練專用', { x:10.8, y:0.55, w:2.0, h:0.35, fontSize:FONT_NOTE, color:COLORS.WHITE,
    fill:{color:COLORS.RIBBON_PURPLE}, align:'center', rotate:45, fontFace:FONT_CN, bold:true });
  s.addText(eyebrow, { x:0.63, y:0.42, w:4, h:0.3, fontSize:FONT_NOTE, color:COLORS.MUTED, bold:true, fontFace:FONT_CN });
  s.addText(title1, { x:0.63, y:0.75, w:5.5, h:0.5, fontSize:FONT_SLIDE_TITLE, color:COLORS.INK_PURPLE, bold:true, fontFace:FONT_CN });
  s.addText(title2, { x:0.63, y:1.27, w:5.5, h:0.5, fontSize:FONT_SLIDE_TITLE, color:COLORS.INK_PURPLE, bold:true, fontFace:FONT_CN });
  s.addText('操作步驟', { x:0.63, y:2.17, w:3, h:0.35, fontSize:FONT_LEAD, color:COLORS.BODY, bold:true, fontFace:FONT_CN });
  let sy = 2.6;
  steps.forEach(st => {
    s.addShape('ellipse', { x:0.63, y:sy, w:0.44, h:0.44, fill:{color:COLORS.ACCENT_VIOLET} });
    s.addText(st.letter, { x:0.63, y:sy, w:0.44, h:0.44, fontSize:FONT_NOTE, color:'FFFFFF', bold:true, align:'center', fontFace:FONT_CN });
    s.addText(st.text, { x:1.24, y:sy-0.03, w:5.0, h:1.4, fontSize:FONT_CONTENT, color:COLORS.BODY, fontFace:FONT_CN, lineSpacingMultiple:1.65 });
    sy += 1.8;
  });
  s.addText('小提醒', { x:7.29, y:0.75, w:3, h:0.4, fontSize:31, color:COLORS.INK_PURPLE, bold:true, fontFace:FONT_CN });
  let ty = 1.35;
  tips.forEach(t => {
    s.addText('▶ ' + t, { x:7.29, y:ty, w:5.3, h:1.1, fontSize:FONT_CONTENT, color:COLORS.BODY, fontFace:FONT_CN, lineSpacingMultiple:1.75 });
    ty += 1.25;
  });
}

// ══ L8 大字宣言 Statement ══
function addStatementSlide(pres, {lines /* string[≤3]，最後一行可標記 accent */, accentIdx, support}) {
  const s = pres.addSlide();
  s.background = { color: COLORS.BG_TOP };
  let y = 2.08;
  lines.forEach((line, i) => {
    s.addText(line, { x:0.67, y, w:6.5, h:0.85, fontSize:42, bold:true, fontFace:FONT_CN,
      color: i === accentIdx ? COLORS.ACCENT_VIOLET : COLORS.STATEMENT_TEAL });
    y += 0.87;
  });
  s.addText(support, { x:0.67, y:y+0.15, w:6.5, h:0.7, fontSize:FONT_CONTENT, color:COLORS.BODY,
    fontFace:FONT_CN, lineSpacingMultiple:1.65 });
  // 右側裝飾圖（network mesh + sparkle badge）：addImage 或 addShape('ellipse',...) 疊多個小圓點手繪
  s.addImage({ path:'assets/bg-network-mesh.svg', x:9.4, y:1.15, w:5.0, h:5.0 });
}
```

---

# 原版（升級前，含後補的中文行高修正）— 僅供追溯

> 下面是升級前的內容：只有色票/字體/五個粗略版型的 pptxgenjs 片段，**沒有 HTML demo、沒有排版驗收**，
> `fontSize` 多落在 8-13pt（遠低於 18pt 下限），line-height 多為西文排法。保留供追溯，**新任務一律用上面的新版**。

**本套沒有 HTML demo（`template-html/` 是空的），規格直接寫 pt / inch，所以不存在 px→pt 誤差。**
→ 版面 13.333 × 7.5 inch = 960 × 540 pt。本檔所有 `fontSize` 都已經是 pt，照抄即可。

🔧 **中文行高修正**：本檔 pptxgenjs 片段裡 `lineSpacing / fontSize` 低於 1.6 的內文全部調到 **1.65 倍**
（條列 1.75 倍）。原本 10pt 配 lineSpacing 14（1.4 倍）是西文排法，中文會擠成一團。標題與大字維持原本緊湊值。

## 〇、整體視覺 DNA

| 元素 | 規格 |
|---|---|
| **調性** | 淨白 + 漸層 + 幾何 + 真人照片 + 企業品牌化 |
| **特色** | **紫藍線性漸層字**（signature）、六邊形蜂巢、對話框半透明、真人商務照 |
| **情緒** | 專業、現代、國際級、親切（人物照提供溫度）|
| **禁忌** | 不用卡通、不用螢光色、不用俗氣字體 |

## 一、色票

```javascript
const COLORS = {
  BG_TOP:        "F0F7FF",
  BG_BOTTOM:     "E8F3FF",
  INK_PURPLE:    "1B1464",
  LINK_BLUE:     "2D7FF9",
  ACCENT_VIOLET: "7B4EF5",
  BODY:          "30334E",
  MUTED:         "6E7194",
  WHITE:         "FFFFFF",
  HEX_TINT:      "D8E6F7",
};
```

**漸層字**（signature）：從 `#1B1464`（左/上）→ `#2D7FF9`（右/下）。
pptxgenjs 不直接支援文字漸層，**替代方案**：
- 方案 A：把漸層標題做成 PNG 圖片再插入
- 方案 B：拆成多個 Text，每段顏色不同（漸進深→淺）
- 方案 C：用純 INK_PURPLE 或 LINK_BLUE 單色

## 二、字體（舊版，含拉丁顯示字；新版已收斂為單一中文堆疊，見上方新版）

```javascript
const FONT = {
  display: "72 Bold",
  title:   "Inter Bold",
  body:    "Inter Regular",
  body_zh: "Microsoft YaHei UI",
};
```

## 十一、速度包（章節頁，舊版數字，未套 18pt 下限）

```javascript
import pptxgen from "pptxgenjs";
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
const s = pres.addSlide();
s.background = { color: "F0F7FF" };
s.addText("1", { x: 0, y: 1.8, w: 13.333, h: 1.0, fontSize: 64, color: "D8E6F7", align: "center", bold: true });
s.addShape("line", { x: 6.3, y: 2.8, w: 0.6, h: 0, line: "1B1464", lw: 1.5 });
s.addText("Introduction", { x: 0, y: 3.0, w: 13.333, h: 1.8, fontSize: 104, color: "1B1464", align: "center", bold: true, fontFace: "Inter" });
s.addText("and Overview", { x: 0, y: 4.8, w: 13.333, h: 1.8, fontSize: 104, color: "2D7FF9", align: "center", bold: true, fontFace: "Inter" });
pres.writeFile("joule-section.pptx");
```

> 其餘舊版版型 1-2-3-4-5 完整片段（含 8-13pt 未合規字級）省略於此摘要，
> 外部版不附完整舊版；**新任務一律用上方新版 8 個版型**。
