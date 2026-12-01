---
name: ppt-build
description: "Builds professional PPT presentations (HTML preview → PPTX output) using your own brand template or the core-layouts style library (gradient-pitch-bw / accenture-style / sap-apphaus …). Use when user asks to: create slides, PPT, presentation, 投影片, 提案, 教案PPT（注意：本 skill 只管把已定案的教案內容做成投影片，教案內容本身的設計/改版不在範圍內）, 分頁規劃, 做PPT, 分頁建議, or template cataloging (模板入庫, 入庫). Also triggers for HTML preview of slides and converting source content to slide structure. Always reads sub-files as needed before producing any output."
---

# PPT Build Skill

## Quick Reference

| Task | Read first |
|------|-----------|
| 標準流程 | [workflow.md](workflow.md) → copy Standard checklist |
| 快速通道 | [workflow.md](workflow.md) → copy Fast Track checklist |
| **動版面 / 密度 / 配色 / 字級對比前**（必讀，鐵律）| **`design-refs/slide-design.md`** — 簡報美感標準 |
| 模板入庫（含把你自己的品牌模板入庫）| [template-entry-sop.md](template-entry-sop.md) |
| Logo 處理 | [logo-sop.md](logo-sop.md) |
| 中文字型規則 | [chinese-font.md](chinese-font.md) |

## Key Paths

> 下表路徑都相對於本 skill 資料夾（預設安裝位置 `~/.claude/skills/ppt-build/`）。

| Resource | Path |
|----------|------|
| 你的公司 logo | 自備透明背景 PNG（深底用反白版、淺底用全彩版），路徑由你提供，見 [logo-sop.md](logo-sop.md) |
| core-layouts library | `core-layouts/` |
| core-layouts index | `core-layouts/README.md` |
| **design-refs（簡報美感標準，動版面前必讀）** | `design-refs/slide-design.md` |
| design-refs 其他（依任務選讀）| 同資料夾 `apple-ppt-design-system.md` / `ppt-teaching-rhythm.md` / `flowchart-visual-preference.md` |
| PPTX QC script | `~/.claude/skills/ppt-build/qc.py` |
| **🔴 HTML → PPTX 轉檔器（Step 7 唯一做法）** | `~/.claude/skills/ppt-build/tooling/html2pptx.py` |
| **🔴 自動檢查（Step 5a／7a，取代逐頁看圖）** | `~/.claude/skills/ppt-build/tooling/deck_check.py` |

## 🔴 第零秒動作（違反 = skill 失效）

**接到任何 PPT 任務，回應用戶的第一件事 = 判斷 Route，把對應 checklist 貼進 response。**

Checklist 出現之前，禁止做任何事：
- ❌ 禁止讀內容檔
- ❌ 禁止設計版面
- ❌ 禁止產 HTML / PPTX

執行順序：
1. Read [workflow.md](workflow.md) §Route 判斷
2. **先判斷是否命中 Rebuild Route**（專案資料夾內已有這案的 HTML/PPTX 產出，或輸出資料夾（例如 `~/Downloads/`）、雲端同步資料夾已有同名/近似 .pptx）——命中就走 Rebuild Route，不進標準流程
3. 沒命中 → 判斷標準流程 or 快速通道
4. **把對應 checklist 貼進 response**（這是用戶看到的第一件事）
5. 執行 Step 0，之後每完成一步就打勾

### 🔴 教學類 PPT 的額外一步

**判斷方法**：來源內容是教案（有授課流程、時間軸、活動指令）→ 就是教學類 PPT。

| 動作 | 為什麼 |
|---|---|
| **分頁規劃（`ppt-plan.md`）之前，先讀 `design-refs/ppt-teaching-rhythm.md`** | 那份檔整理了**講者實際上課會用到的頁型**（章節過場／提示卡／漸進披露／金句衝擊頁…）與「一個教案節點 ≈ 3–5 張投影片」的擴張規律。不讀 → 你會產出一堆乾淨的知識頁，講者上課前得再全部手改一次 |
| 內容來源＝**該案版號最大的那一份教案** | 不准寫死 `教案.md`（可能已有 `教案二版.md`） |
| 產出後，**上課用檔一律視為講者的活文件** | 講者上課前一定會手改。之後要改頁面 → 走 Rebuild Route（只產獨立新檔讓講者自己貼），除非講者明說「整份重新產生」 |

🔴 **這是一個循環，不是單向交付**：
```
定案教案 → ppt-plan.md 分頁規劃（讀教學節奏參考）→ ppt-build 產出
   → 講者手改 → 上課 → 比對講者手改版 → 把常加的頁型補回教學節奏參考 ↺
```
定位「講者手改版」時**沿用本 skill 的 Rebuild Route 搜尋邏輯**（專案資料夾／輸出資料夾／雲端同步資料夾），不另寫一套。

**🔴 過程中想讓使用者看一眼版面/內容，也視為交付動作**——用截圖代替真檔案 = 違反 Rule 0，截圖只能自己內部核對用，絕不當交付物。

## 🔴🔴 強制視覺把關（違反 = 重大事故）

**這四條全部有對應 checkbox 在 [workflow.md](workflow.md) checklist 上。checklist 是唯一執行載體——沒打勾 = 沒做。**

1. **動版面前必讀 `design-refs/slide-design.md`**（checklist Step 3.5）
   簡報美感標準：一頁一概念、一概念 ≤3 個重點、連續高密度頁後必接一頁輕的、極端字級對比、≤5 色、13 項設計檢查清單。**這是「字級合規但還是醜」的唯一解藥**——本 skill 其他地方只管得到字級下限，管不到好不好看。

2. **產出後強制跑 `deck_check.py`**（checklist Step 5a/5b、7a）
   `Read HTML` **不算 QC**：留白、爆框、重疊是 render 後才存在的事實，讀 CSS 數字看不出來。
   🔴 **不逐頁 Read PNG**：爆框／疊字／超出投影片／字級字型／PPT 跟 HTML 走樣，全部由 `deck_check.py` 用程式判斷；agent 只看它挑出來的 `issues_pNN.png`，加上 6 頁一張的拼板看整體美感。**且必須在使用者 review（Step 6）之前**——FAIL 就回去重排，不准往下。

3. **logo 一律用真實圖檔 base64**（checklist Step 0a）
   深底用反白版、淺底用全彩版，保持原圖比例、不拉伸。**嚴禁 CSS 假畫 logo（色塊＋字母）**——demo 裡用 CSS 畫的 logo 只是佔位，必須換掉，HTML 產出後 grep 複驗。

4. **內容少 ≠ 留白**（checklist Step 4b）
   版型選定後先 render 該套 demo 親眼看過，再開始排版（Step 4b）。爆框或大片留白靠 Step 5a 的 render 抓，不做事前容量估算。

> Why：曾有一份 HTML 套了版型，卻沒對「內容量 vs 版面」做設計把關 → 大片留白、字級沒調、又用 CSS 假 logo。此段為此成文。
> 補：上面第 2–4 條原本只寫在散文區、checklist 一個 checkbox 都沒加，等於長任務中不存在；且 workflow.md 曾留著「Read HTML 就能 QC」「PNG 是備用」的反向指示，實際執行時贏的是舊的那句。已全部改為 checkbox ＋ 刪除矛盾句。
> 第 1 條 design-refs：skill 曾在搬移位置時整份 design-refs 沒帶過去，只剩字級下限、沒有任何美感標準——這就是「合規但還是醜」的來源。安裝或搬移本 skill 時，確認 `design-refs/` 有一起過去。
> 🔴 第 2 條改版：舊流程 Step 7 只寫「用 pptxgenjs」卻沒給工具，每份都手寫上千行轉換程式、用猜的算文字高度；Step 5a／7a 又規定逐頁用眼睛看、HTML 與 PPTX 各看一輪——一份 42 頁的簡報花 51 分鐘、168 頁花 1 小時 44 分，**慢的不是人，是流程**。改成 `html2pptx.py`（讀瀏覽器算好的位置直接照抄）＋ `deck_check.py`（程式判斷＋只看問題頁）後實測：42 頁轉檔＋檢查 36 秒、30 頁 49 秒，逐頁比對跟 HTML 一致。原第 2 條原文：「每頁產出後強制 render PNG → Read PNG 用眼睛看（checklist Step 5a/5b）…指令與切頁腳本寫死在 workflow.md Step 5a」。

### ui-ux-pro-max = 選用工具（若你有安裝）

不是「不能跳過」的關卡。原因：它是 web/mobile 設計資料庫（React / Vue / SwiftUI / landing page），全檔對 `slide` / `ppt` / `16:9` 零命中，對 16:9 投影片版面零覆蓋；它輸出的配色 token / 字體 token 又被 Rule 0（CSS 照抄 core-layouts、不准重寫）與 [chinese-font.md](chinese-font.md) 寫死的字級結構性排除。留著當「已做視覺把關」的交代只會稀釋其他鐵律的權威。

**要用可以，但不得取代上面第 1 條 design-refs。**

## Iron Rules (never skip, never negotiate)

| Rule | Where |
|------|-------|
| 貼 checklist = 第零秒，沒貼不能動 | 本檔 §第零秒動作 |
| Logo = real base64, never placeholder | [logo-sop.md](logo-sop.md) |
| HTML = single self-contained file (CSS inline, images base64) | [workflow.md](workflow.md) Step 5 |
| Source content md = read-only, never edit | [workflow.md](workflow.md) Rule 1.5 |
| CSS = copy from core-layouts demo, never rewrite from scratch | [workflow.md](workflow.md) Rule 0 |
| Delivery format = .pptx only（含過程中給使用者看一眼，截圖不算交付） | [workflow.md](workflow.md) Rule 0 |
| 🔴 已交付/已存在的 PPTX 一律先走 Rebuild Route，禁止直接重建覆蓋 | [workflow.md](workflow.md) §Route 判斷、Rule 7 |
| Chinese slides = redesign font sizes from English template | [chinese-font.md](chinese-font.md) |
| 🔴 動版面／密度／配色／字級對比前 = 必讀 design-refs/slide-design.md | 本檔 §強制視覺把關 ①、[workflow.md](workflow.md) Step 3.5 |
| 🔴 視覺 QC = `deck_check.py`（程式判斷＋只看它挑出的問題頁與拼板）。`Read HTML` 不算 QC，也不逐頁 Read PNG | 本檔 §強制視覺把關 ②、[workflow.md](workflow.md) Step 5a |
| 🔴 視覺 QC 必須在使用者 review 之前；FAIL 回 Step 5 重排，不准往下 | [workflow.md](workflow.md) Step 5b / Rule 6 |
| 🔴 版型選定後先 render demo 親眼看；HTML 出來跑 `deck_check.py <html>`；PPTX 出來跑 `deck_check.py <html> <pptx>` | [workflow.md](workflow.md) Step 4b / 5a / 7a |
| 🔴 **HTML → PPTX 只准用 `tooling/html2pptx.py`，禁止手寫任何轉換程式**（python-pptx 或 pptxgenjs 都一樣禁）| [workflow.md](workflow.md) Step 7 |
| 🔴 **字級不合規要在 HTML 階段修掉**（`deck_check.py <html>` 會跑 qc.py），不准到 PPTX 才把字放大 | [workflow.md](workflow.md) Step 5a、[chinese-font.md](chinese-font.md) |
| PPTX 完成後 = `deck_check.py <html> <pptx>` 全部通過（含 qc.py 0 violations）→ 回報 → 等使用者確認才算完成 | [workflow.md](workflow.md) Step 7–8 |
| 企業客戶培訓/諮詢提案 = 用 `core-layouts/README.md` 模板一覽標註「自家品牌｜企業培訓／顧問提案預設」的那套（入庫時照 [template-entry-sop.md](template-entry-sop.md) Step 8 加註）；沒有這個標註就自動用 **`sap-joule-workshop-guide`**（淨白＋紫藍、已通過 G1–G5 排版驗收），不問版型，除非使用者明確指定其他 | [workflow.md](workflow.md) Step 4 |
