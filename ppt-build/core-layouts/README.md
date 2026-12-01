# PPT 模板知識庫 — core-layouts

> **共 8 套模板**（此行是模板數量的唯一出處；別處若寫其他數字以本行為準）。
> 全部 8 套皆有 HTML demo、0 套只剩設計語言分析。
>
> **目的**：持久化存放拆解過的 PPT 模板設計語言，避免重複解包。
> **格式**：每套模板一個資料夾，結構統一（見下方規範）。
> **設計規範文件**（非模板）→ 放在 `../design-refs/`，不在本目錄。
> **入庫規範**：`~/.claude/skills/ppt-build/template-entry-sop.md`（含排版驗收五關 G1–G5）
>
> ⚠️ **名稱帶 Accenture／SAP／Section 的模板只是風格研究**：非官方、與該公司無關，demo 不含對方 logo。
> **原始參考檔不隨外部版附上**（original.pdf／original.pptx、原稿逐頁掃圖都沒有）；要做自己的品牌簡報，請用你自己的品牌模板照 `template-entry-sop.md` 入庫。

---

## 模板一覽（8 套）

| 資料夾 | 名稱 / 調性 | 版面 | 主色 | 檔案狀態 | 排版驗收 |
|--------|------------|------|------|---------|---------|
| `sap-apphaus/` | SAP AppHaus 風 — 色彩分區 + 幾何橫列 | 16:9 | 7 色 dual-tone | ⚠️ 無 render 存證 | 🔧 驗收中 |
| `greenbigtitle/` | Green Big Title — 黑 nav bar + teal 大字 impact，10 版型 | 16:9 | 黑 + `#2DDEC8` | ✅ 齊全 | ✅ **通過**（2026-09-16，G1–G5 全綠；demo 整份重建為固定 960×540px 並灌入中文，補齊 10 張 render PNG）|
| `creative-brief-agency/` | Creative Brief Agency — 黑底螢光綠超粗 condensed，18 版型 | 16:9 | 黑 + 螢光綠 | ⚠️ 無 render 存證 | 🔧 **主要問題已修**（字體代用問題解決＋D/F/G/L 四版型換真中文驗證通過，詳 analysis.md）。**未跑滿 18 版型的完整 G1–G5**，其餘 14 版型未逐一驗證 |
| `green-proposal-vertical-a4/` | Proposal 直式 A4 — 深綠 + 螢光黃綠 + 黃，12 版型 | A4 直式 | 深綠 + 黃 | ⚠️ 無 render 存證 | 🔧 驗收中 |
| `sap-joule-workshop-guide/` | SAP Joule Workshop 風 — 淨白 + 紫藍漸層 + 六邊形，8 版型 | 16:9 | 白 + 紫藍 | ✅ 齊全 | ✅ **通過**（2026-09-16，G1–G5 全綠；G4 修正 TOC 第5列被裁、Activity 側欄第3條溢出兩處 bug）|
| `section-ai-proficiency-report/` | Section AI Report 風 — 純黑 + 螢光拼貼 + 襯線大字，7 版型 | A4 直式 | 黑 + 螢光 | ✅ 齊全 | ✅ **通過**（2026-09-16，G1–G5 全綠；G1 修正 15 處字級違規，G4 修正封面文字遭色塊遮蔽等 2 處問題）|
| `accenture-style/` | Accenture Style 風 — 白底 + 紫 pullquote + 企業旗艦研究報告，20 版型 | 16:9 | 白 + 紫 `#7B2D8B` | ⚠️ 無 render 存證 | 🔧 驗收中 |
| `gradient-pitch-bw/` | Gradient Pitch BW — 黑白漸層雙模 + 超大 Ultra Black 標題 + 圓角卡片，11 版型 | 16:9 | 黑白灰（純單色） | ⚠️ 無 render 存證 | 🔧 驗收中 |

> **自家品牌預設**：把自己公司的品牌提案模板入庫後，在它這一列的「名稱 / 調性」欄加註 `自家品牌｜企業培訓／顧問提案預設`（全庫只能有一套，見 `template-entry-sop.md` Step 8）。企業培訓或顧問提案會直接用這套；目前沒有任何一套有這個標註，所以預設用 `sap-joule-workshop-guide`。
>
> **A4 直式模板**（`green-proposal-vertical-a4`、`section-ai-proficiency-report`）：轉檔器 `tooling/html2pptx.py` 目前只輸出 16:9 PPTX，A4 直式模板無法轉出正確尺寸的 PPTX，只適合當 HTML 版面參考或自行列印。要做 PPTX 請選 16:9 的模板。

### ⚠️ `creative-brief-agency` 壞在哪

**歷史成因**：`template-html/all-layouts-demo.html` 的 `.page` 原本寫死 `font-size:1px` 當百分比字級基準
（作者原意應是 `1cqw`），導致子元素的 `960%` / `1200%` / `1733%` 全部塌掉——
封面主標只有 17.7pt、內文 1.5pt、圖說 1.4pt，整套 render 不出來。這狀態下它掛著「✅ 完整」在選型表裡待了兩個月。

**修復過程**：基準值後來已修掉（改為 `font-size: calc(var(--page-w) / 128)`），字級恢復正常。
但**重新 render 後封面仍是壞的**：

- `.A .title` 容器寬 `42%`（≈395px），`.A .title span` 字級 `1733%`（≈163px）
  → "CREATIVE" 一行實寬約 650px，**溢出容器並被右側 `.A .photo`（`right:0; width:50%`）裁掉**，
  render 出來只看得到 "CREATIV" 被切一半
- 之後再修了 Display 字體代用（改內嵌超窄體），D/F/G/L 四個長單字大標版型換真中文驗證通過（詳 analysis.md）

**現況（G1–G4 腳本重跑）**：仍未過 G1（字級是 `%` 制，無法靜態稽核）、G2（`font-family` 未以 `'Microsoft YaHei UI'` 起首）、
G3（可見中文字數不足 300）、G4（無 render 存證）。

**結論**：維持 🔧，**不進選型表**。待負責人複驗封面溢出 + 補中文示範文字 + 補 render 存證，跑完 G1–G5 全綠再改回。

### 兩欄分別代表什麼

**檔案狀態** = 檔案齊不齊（結構性，用 `ls` 就能查）

| 標記 | 條件 |
|------|------|
| ✅ 齊全 | `analysis.md`（或 `layout.md`）+ `template-html/all-layouts-demo.html` + `sample-pages/` 裡有 `render-*.png` 驗收證據 |
| ⚠️ 無 render 存證 | 有 demo，但還沒有 `sample-pages/render-*.png`（原始參考檔不隨外部版附上，render 證據也還沒補；外部版不放空資料夾）|
| 📄 analysis only | 只有設計語言分析，尚未拆 HTML+CSS |

**排版驗收** = 打開來能不能用（G1–G5，見 `template-entry-sop.md`）

| 標記 | 意思 |
|------|------|
| ✅ 通過 | G1–G5 全過。**只有這個狀態能進下面的選型表** |
| 🔧 驗收中 | 檔案齊但五關還沒全過（字級 / 中文字型 / 中文示範文字 / render 存證 有缺） |
| ⚠️ 損壞待修 | render 出來是壞的。**從選型表移除** |

> 🔴 **「檔案齊」≠「能用」。** 舊版 README 只有一欄「狀態」，看的是檔案在不在，
> 於是 `creative-brief-agency` 這種 render 不出來的模板照樣掛著「✅ 完整」躺在選型表裡兩個月。
> 兩件事拆成兩欄，就是為了讓這種事不能再發生。

---

## 🔴 目前全庫排版驗收狀態

**8 套模板，目前 3 套通過 G1–G5**：`greenbigtitle`、`sap-joule-workshop-guide`、`section-ai-proficiency-report`。
其餘 5 套是早期入庫的，當時的 SOP 沒有任何排版驗收條款，`chinese-font.md` 一次都沒被引用，
所以全是「英文原稿逆向 → 直接入庫 → 標 ✅ → 進選單」。G1–G4 腳本重跑的共通問題：

| 問題 | 影響範圍 |
|------|---------|
| 內文遠低於 18pt | `accenture-style` 最小 6.8pt、`gradient-pitch-bw` 6.0pt、`sap-apphaus` 1 處 inline 9.0pt |
| demo 沒被中文測過（可見中文字數不足 300）| `accenture-style`（0 字）、`gradient-pitch-bw`（0 字）、`green-proposal-vertical-a4`、`creative-brief-agency` |
| 字級用 `clamp()`/`vw`/`%`，隨視窗浮動、無法換算 pt | `sap-apphaus`、`green-proposal-vertical-a4`、`creative-brief-agency` |
| 中文字型堆疊沒以 `'Microsoft YaHei UI'` 起首 | `green-proposal-vertical-a4`、`creative-brief-agency` |
| 無 demo render 存證（沒人看過長什麼樣）| 上述 5 套 |
| 沒有 `assets/` 素材（入庫 Step 3 從沒執行）| 除 `sap-joule-workshop-guide` 外全部 |

### 這期間怎麼用這些模板（**重要**）

模板本身的**版型骨架、配色、座標仍然可用**——壞的是字級與中文適配。所以：

1. 照 `workflow.md` Step 4 選定並 fork 模板後，**一定要跑 `chinese-font.md` 的中文改造 checklist**
   （標題 ≥32pt、內文 ≥18pt、表格 ≥14pt、行高放寬、字距減半）。**不要沿用 demo 的字級。**
2. demo 裡的 px 是**設計比例**，不是 PPTX 的 pt。換算：`pt = px × (960 ÷ .slide 的 px 寬)`。
3. 產出後跑 `python3 ~/.claude/skills/ppt-build/tooling/deck_check.py <html>`（含 qc.py 字級字型檢查），只看它挑出的 `issues_pNN.png` 與 6 頁一張的拼板 `sheet_NN.png`，全部通過才回報完成（見 `workflow.md` Step 5a）。

### 修好一套之後要做什麼

```bash
# 1) 跑 G1–G4（腳本在 template-entry-sop.md，存到 /tmp 等暫存資料夾再跑，不要存進 skill 資料夾）
python3 /tmp/gate.py <模板>/template-html/all-layouts-demo.html

# 2) G4 render + 人眼看過每張 PNG、G5 對比表算過 → 兩項腳本驗不了，要自己做
# 3) 全綠 → 把上表該列改成 ✅ 通過（附日期）→ 才准加進下面的選型表
```

---

## 怎麼選模板

> ⚠️ 下列推薦**只代表風格適配**，不代表已通過排版驗收。用之前先看上表該套的「排版驗收」欄。
> `creative-brief-agency` 已因損壞從本節全部移除。
> 要用自己公司的品牌模板 → 先照 `template-entry-sop.md` 入庫，再自行加進下列表格。

### 依受眾
| 受眾 | 推薦 |
|------|------|
| 高階主管、政府、傳統企業 | `green-proposal-vertical-a4` / `sap-joule-workshop-guide` / `accenture-style` |
| HR、培訓負責人 | `sap-apphaus` / `sap-joule-workshop-guide` |
| 行銷、品牌、創意 | `section-ai-proficiency-report` / `greenbigtitle` |
| 對外活動／Expo／公開演講 | `greenbigtitle` / `gradient-pitch-bw` |
| 科技業內部培訓 | `sap-apphaus` / `greenbigtitle` |
| 投資人 Pitch、B2B 商務簡報 | `gradient-pitch-bw` / `accenture-style` |
| 研究報告、白皮書 | `accenture-style` / `section-ai-proficiency-report` / `green-proposal-vertical-a4` |
| 顧問公司、專業服務業 | `accenture-style` / `sap-joule-workshop-guide` |

### 依場景
| 場景 | 推薦 |
|------|------|
| 投影（現場） | `sap-apphaus` / `greenbigtitle` / `gradient-pitch-bw` |
| 印刷 / PDF 閱讀 | `green-proposal-vertical-a4` / `section-ai-proficiency-report` / `accenture-style` |
| 工作坊教材 | `sap-apphaus` / `sap-joule-workshop-guide` |
| B2B 提案 | `accenture-style` / `sap-joule-workshop-guide` / `green-proposal-vertical-a4` |
| AI / 科技主題課程 | `greenbigtitle` / `sap-apphaus` |
| 年度報告 / 旗艦研究報告 | `accenture-style` |
| 融資 Pitch / 投資人路演 | `gradient-pitch-bw` |

### 依情緒
| 想要感覺 | 推薦 |
|---------|------|
| 現代科技、大器 | `greenbigtitle` |
| 乾淨專業、色彩系統強 | `sap-apphaus` |
| 衝擊力、年輕酷 | `gradient-pitch-bw`（`creative-brief-agency` 通過驗收前先用這套）|
| 正式穩重、專業顧問感 | `green-proposal-vertical-a4` / `accenture-style` |
| 輕盈乾淨、現代提案 | `sap-joule-workshop-guide` |
| 暗色有態度 | `section-ai-proficiency-report` |
| 權威、研究型、企業旗艦 | `accenture-style` |
| 極簡黑白、高級商務 | `gradient-pitch-bw` |

### 選完之後：用「容量」決定這頁配不配得上這個版面

風格對了，**內容量也要對**。每套 `analysis.md` 的 Layout Catalog 有「容量（N 條 × N 字）」欄，
記載該版型在合規字級（內文 18pt）下實際裝得下多少中文字。

- 內容 **少於**容量 → 版面會空，換更少格子的版型或加圖
- 內容 **超過**容量 → **拆頁，不要縮字級**（縮字級是全庫字級失守的起點）

已量測完成：`accenture-style`（20 版型）、`greenbigtitle`（10 版型，在 `layout.md`）、`sap-joule-workshop-guide`（8 版型）、`section-ai-proficiency-report`（7 版型）。
其餘模板的容量欄待補——補的方法見 `template-entry-sop.md` Step 6。

---

## 資料夾結構規範

每套完整模板的標準結構：

```
<模板名>/
├── analysis.md        ← 設計語言分析（色票/字體/版型/XY座標/容量）
├── assets/            ← 從模板抽出的素材（bg-*.png / icon-*.png）
├── sample-pages/      ← render-*.png（驗收證據）；原始參考檔（original.pdf/pptx）自己留存，不隨外部版附上
└── template-html/
    └── all-layouts-demo.html   ← 自包 HTML，所有版型 demo
```

> 注意：`greenbigtitle/` 用 `layout.md` 而非 `analysis.md`，內容等效，未來整理時統一為 `analysis.md`。

---

## 座標系統

| 版面 | 尺寸 | pptxgenjs 設定 |
|------|------|---------------|
| 16:9 寬螢 | 13.333 × 7.5 inch | `LAYOUT_WIDE`（預設）|
| A4 直式 | 8.27 × 11.69 inch | `pres.defineLayout(...)` |
| US Letter 直式 | 8.5 × 11 inch | `pres.defineLayout(...)` |

單位一律 **inch**（不用 pt / cm / px）。

### HTML demo 的 px → pt 換算

| 版面 | 寬（pt）| demo `.slide` 寬（px）| `--px-per-pt` |
|------|--------|---------------------|--------------|
| 16:9 | 960 | 1280 | 0.75 |
| 16:9 | 960 | 1200 | 0.80 |
| A4 直式 | 595.4 | 620 | 0.96 |

`pt = px × --px-per-pt`。每套 demo 的 `:root` 都必須宣告 `--slide-w` 與 `--px-per-pt`，
否則字級無法稽核（入庫五關 G1 會直接擋下）。

---

## 待拆解（已有 analysis，尚未做 HTML demo）

（目前無。原列的 analysis-only 模板已全數完成 HTML demo，排版驗收狀態見上方模板一覽表。）

> ~~`creative-brief-agency`~~ / ~~`green-proposal-vertical-a4`~~ / ~~`sap-joule-workshop-guide`~~ / ~~`section-ai-proficiency-report`~~ — 已做 HTML demo（`creative-brief-agency`、`green-proposal-vertical-a4` 尚未通過排版驗收；其餘 2 套已通過 G1–G5）

---

## 版本紀錄

- **外部版**：只收 8 套風格參考模板，品牌自有模板已移除；原始參考檔（original.pdf／original.pptx、原稿逐頁掃圖）不隨外部版附上；「檔案狀態」改以 `render-*.png` 驗收證據判定；用 G1–G4 腳本重跑後更新「目前全庫排版驗收狀態」與容量量測清單
- **v2.9 / 2026-09-16**：模板重建並跑完 Template Entry SOP Step 1/3/4/5/6/7，G1–G5 排版驗收全數通過，狀態由「📄 analysis only」或「🔧 驗收中」升為「✅ 完整」——`section-ai-proficiency-report`（7 版型）、`sap-joule-workshop-guide`（8 版型）、`greenbigtitle`（10 版型，同時補齊原本缺的 sample-pages）。過程中各套均在 G1（字級）/ G4（render 人眼複查）/ G5（對比）任一關卡抓到並修正真實問題（詳見各列備註），非空跑腳本交差。「待拆解」清單清空。這幾套均已具備進入「怎麼選模板」三張選型表的資格
- **v2.8 / 2026-08-11**：入庫規範大修。`template-entry-sop.md` 新增**排版驗收五關 G1–G5**（字級 18pt 下限＋pt 換算層／中文字型堆疊／中文示範文字／render PNG 人眼確認／對比 3:1），任一 fail 不准入庫；analysis.md 的 Layout Catalog 新增**「容量（N 條 × N 字）」**必填欄，`accenture-style` 已補測完成。README：「狀態」欄拆成**檔案狀態 + 排版驗收**兩欄；`creative-brief-agency` 由「✅ 完整」改標 **⚠️ 損壞待修**並移出三張選型表；`greenbigtitle` 的「✅ 完整」更正為「⚠️ 缺 sample-pages」。稽核結論：當時有 demo 的模板 0 套通過五關
- **v2.4 / 2026-05-10**：`gradient-pitch-bw` 新入庫（11 版型 HTML demo + analysis.md）；雙模黑白漸層 Pitch Deck
- **v2.3 / 2026-05-10**：`accenture-style` 新入庫（20 版型 HTML demo + analysis.md）；README 更新選模板推薦表
- **v2.2 / 2026-05-10**：`creative-brief-agency` 補完 HTML demo（18 版型）；升為 ✅ 完整
- **v2.1 / 2026-05-10**：`green-proposal-vertical-a4` 補完 12 版型目錄 + HTML demo；合併重複入庫的 `green-saleskits`（同源 PDF）
- **v2.0 / 2026-05-10**：全面重構——平面 .md → 統一資料夾格式；`brand-guidelines/` 改名 `greenbigtitle/`；設計規範移至 `../design-refs/`；README 重寫
- **v1.1 / 2026-05-09**：合併原 README + INDEX
- **v1.0 / 2026-04-16**：初版模板拆解固化
